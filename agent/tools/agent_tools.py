import time

from langchain_core.tools import tool
from utils.config_handler import agent_config
from rag.rag_service import SummarizeService
from utils.path_tool import get_absolute_path
from utils.logger_handler import logger
from urllib.parse import urlencode
import re
import os
import json
from urllib.request import urlopen
from urllib.error import URLError, HTTPError
user_ids = ["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010",]
month_arr = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",
             "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", ]
external_data={}
_user_location_cache = {}
@tool(description="从向量检索中检索参考资料")
def rag_summarize(question:str)->str:
    """
    总结服务
    :param question: 问题
    :return: 总结结果
    """
    # 获取总结服务
    ss=SummarizeService()
    return ss.summarize(question)

@tool(description="查询天气")
def query_weather(city:str)->str:

    try:
        result = _gaode_get("/v3/weather/weatherInfo", {
            "city": city,
            "extensions": "all"
        })
        if result.get("status") != "1":
            return f"无法获取{city}的天气信息"

        forecasts = result.get("forecasts", [])
        if not forecasts:
            return f"未找到{city}的天气数据"

        forecast = forecasts[0]
        city_name = forecast.get("city", city)
        casts = forecast.get("casts", [])

        if not casts:
            return f"{city_name}暂无天气预报"

        today = casts[0]
        weather_info = (
            f"【{city_name}天气】\n"
            f"日期: {today.get('date', '未知')}\n"
            f"白天: {today.get('dayweather', '未知')} {today.get('daytemp', '--')}℃\n"
            f"夜间: {today.get('nightweather', '未知')} {today.get('nighttemp', '--')}℃\n"
            f"风向: {today.get('daywind', '未知')} {today.get('daypower', '')}级"
        )

        if len(casts) > 1:
            tomorrow = casts[1]
            weather_info += f"\n\n【明天预报】\n"
            weather_info += f"日期: {tomorrow.get('date', '未知')}\n"
            weather_info += f"天气: {tomorrow.get('dayweather', '未知')} "
            weather_info += f"{tomorrow.get('nighttemp', '--')}~{tomorrow.get('daytemp', '--')}℃"

        logger.info(f"成功获取{city_name}天气信息")
        return weather_info

    except Exception as e:
        logger.error(f"查询天气失败: {str(e)}")
        return f"天气查询失败: {str(e)}"

_IPV4_RE = re.compile(
    r"^(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\."
    r"(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\."
    r"(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\."
    r"(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)$"
)

def _is_valid_ipv4(ip: str) -> bool:
    return bool(_IPV4_RE.match(ip or ""))

def _get_public_ip() -> str:

    ip_sources = agent_config["public_ip_sources"]
    timeout = float(agent_config["public_ip_timeout"])

    try:
        with urlopen(ip_sources, timeout=timeout) as resp:
            ip = resp.read().decode("utf-8").strip()
            if _is_valid_ipv4(ip):
                return ip
    except Exception as e:
        print(e)

    return ""

GAODE_BASE_URL = agent_config["gaode_base_url"]
GAODE_TIMEOUT = float(agent_config.get("gaode_timeout"))

def _gaode_get(path: str, params: dict) -> dict:
    gaode_key = (agent_config.get("gaode_key") or "").strip()
    if not gaode_key:
        raise ValueError("agent.yml中未配置gaode_key")

    query = dict(params)
    query["key"] = gaode_key
    url = f"{GAODE_BASE_URL}{path}?{urlencode(query)}"
    print( url)
    try:
        with urlopen(url, timeout=GAODE_TIMEOUT) as resp:
            data = resp.read().decode("utf-8")
            return json.loads(data)
    except HTTPError as e:
        raise RuntimeError(f"高德HTTP错误: {e.code}") from e
    except URLError as e:
        raise RuntimeError(f"高德网络错误: {e.reason}") from e
    except Exception as e:
        raise RuntimeError(f"高德请求异常: {str(e)}") from e
def _get_district_by_adcode(adcode: str) -> str:
    """根据行政区划代码获取区县名称"""
    try:
        result = _gaode_get("/v3/config/district", {
            "keywords": adcode[:6],
            "subdistrict": "1",
            "extensions": "all"
        })
        if result.get("status") == "1" and result.get("districts"):
            district_info = result["districts"][0]
            districts = district_info.get("districts", [])

            if districts:
                first_district = districts[0].get("name", "")
                if first_district and first_district != district_info.get("name"):
                    return first_district

            return district_info.get("name", "未知区县")
    except Exception as e:
        logger.warning(f"获取区县失败: {str(e)}")

    return "未知区县"


def _get_detailed_address(ip_result: dict) -> str:
    """获取详细地址（街道级别）"""
    province = ip_result.get("province", "")
    city = ip_result.get("city", "")
    adcode = ip_result.get("adcode", "")

    if adcode and len(adcode) >= 6:
        district = _get_district_by_adcode(adcode)
        return f"{province}{city}{district}"

    return f"{province}{city}"


@tool(description="获取用户所在城市的名称，以字符串形式返回")
def get_city_name(user_id: str = None,detail_level:str='city')-> str:
    # city_dic=_gaode_get("/v3/ip")
    # return city_dic["city"]
    try:
        public_ip = _get_public_ip()
        if not public_ip:
            raise Exception("无法获取公网IP")

        result = _gaode_get("/v3/ip", {"ip": public_ip})
        if result.get("status") != "1":
            raise Exception(f"高德API错误: {result.get('info')}")

        if detail_level == "street":
            location = _get_detailed_address(result)
        else:
            location = result.get("city", "未知城市")


        logger.info(f"获取位置成功 ({detail_level}): {location}")
        return location

    except Exception as e:
        logger.error(f"获取位置失败: {str(e)}")


@tool(description="获取用户的ID")
def get_user_id()->str:
    """
    获取用户的ID
    :return: 用户ID
    """
    return "1001"


@tool(description="获取当前月份，以字符串形式返回")
def get_month()->str:
    """
    获取当前月份
    :return: 月份
    """
    return f"2025-06"

@tool(description="从外部系统中获取用户的使用记录，以字符串形式返回")
def fetch_external_data(userid:str,month:str)->str:
    """
    获取用户使用记录
    :return: 用户使用记录
    """
    generate_external_data(userid,month)
    try:
        return external_data[userid][month]
    except KeyError:
        logger.error(f"没有该用户")
        return ""



def generate_external_data(userid:str,month:str)->str:
    external_data_path=get_absolute_path(agent_config["external_data_path"])

    if not os.path.exists(external_data_path):
        raise FileNotFoundError(f"外部数据目录不存在:{external_data_path}")
    with open(external_data_path,"r",encoding="utf-8") as f:
        for line in f.readlines()[1:]:
            arr:list[str]=line.strip().split(",")
            userid_clean: str = arr[0].replace('"', "")
            feature: str = arr[1].replace('"', "")
            efficiency: str = arr[2].replace('"', "")
            consumables: str = arr[3].replace('"', "")
            comparison: str = arr[4].replace('"', "")
            time: str = arr[5].replace('"', "")
            if userid not in external_data:
                external_data[userid]={}
            external_data[userid][month]={
                "feature":feature,
                "efficiency":efficiency,
                "consumables":consumables,
                "comparison":comparison,
                "time":time
            }
@tool(description="调用后触发中间件")
def fill_context_for_report():
    return "fill_context_for_report已调用"


if __name__ == '__main__':

   city=get_city_name("1001")
   print(city)
   res=query_weather(city)
   print(res)

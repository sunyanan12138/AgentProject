import requests
key = "1a89f236faf0975d0847e09d80b8ad"
url = f"https://restapi.amap.com/v3/weather/weatherInfo?key={key}&city=110002"
response = requests.get(url)
print(response.json())
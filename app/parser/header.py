from urllib.parse import quote

def get_headers(url: str, device_id: str, user_agent: str, bearer: str) -> dict:
    return {
            'accept': '*/*',
            'accept-language': 'en-GB,en-US;q=0.9,en;q=0.8,ru;q=0.7',
            'authorization': f'Bearer {bearer}',
            'deviceid': device_id,
            'priority': 'u=1, i',
            'referer': quote(url, safe=":/?=&%"),
            'sec-ch-ua': '"Google Chrome";v="159", "Not/A)Brand";v="8", "Chromium";v="159"',
            'sec-ch-ua-mobile': '?1',
            'sec-ch-ua-platform': '"Android"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-origin',
            'user-agent': user_agent,
            'x-queryid': 'qid93770432179787694520261225141049',
            'x-requested-with': 'XMLHttpRequest',
            'x-spa-version': '14.38.2',
            'x-userdata': 'AQNdAAhfAAheAAgAAAAAAAAACD-x9wR9wR9wQJSQAAAAAAA',
            'x-userid': '182235887',
        }
def get_cookies(token: str, device_id: str) -> dict:
    return {
        'wbx-validation-key': token,
        'x_guardium_token': token,
        'x_wbaas_token': token,
        'wb_ssr_context': f'%7B%22userId%22221%3Anull%2C%22userLocale%22%3A%22ru%22%2C%22longitude%22%3A37.62215%2C%22latitude%22%3A55.753462%2C%22dest%22%3A%221259570991%22%2C%22version%22%3A1%2C%22siteLocale%22%3A%22ru%22%2C%22lang%22%3A%22ru%22%2C%22kidsMode%22%3Afalse%2C%22deviceId%22%3A%22{device_id}%22%2C%22isEmployee%22%3Anull%7D',
        '_wbauid': f'93770323112{str(device_id)}21797876945',
    }
from dataclasses import field

import flet as ft
import requests


@ft.control
class AreaTile(ft.ListTile):
    area_name: str = ""
    area_code: str = ""

    def init(self):
        self.title = ft.Text(self.area_name)
        self.subtitle = ft.Text(self.area_code)
        self.data = self.area_code


@ft.control
class WeatherCard(ft.Container):
    bgcolor: ft.Colors = ft.Colors.WHITE
    border_radius: ft.BorderRadius = field(
        default_factory=lambda: ft.BorderRadius.all(15)
    )
    padding: int = 15
    height: int = 180

    forecast_date: str = ""
    weather_code: str = ""
    min_temp: str = ""
    max_temp: str = ""

    def init(self):
        icon, weather = self.get_weather(self.weather_code)

        self.content = ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text(self.forecast_date[:10], size=14),
                ft.Text(icon, size=36),
                ft.Text(weather, size=15),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            self.format_temp(self.min_temp),
                            color=ft.Colors.BLUE
                        ),
                        ft.Text("/"),
                        ft.Text(
                            self.format_temp(self.max_temp),
                            color=ft.Colors.RED
                        )
                    ]
                )
            ]
        )

    def get_weather(self, code):
        weather_codes = {
            "100": ("☀️", "晴れ"),
            "101": ("🌤️", "晴時々曇"),
            "102": ("🌦️", "晴一時雨"),
            "103": ("🌦️", "晴時々雨"),
            "104": ("🌨️", "晴一時雪"),
            "105": ("🌨️", "晴時々雪"),
            "106": ("🌨️", "晴一時雨か雪"),
            "107": ("🌨️", "晴時々雨か雪"),
            "110": ("🌤️", "晴のち時々曇"),
            "111": ("🌤️", "晴のち曇"),
            "112": ("🌦️", "晴のち一時雨"),
            "113": ("🌦️", "晴のち時々雨"),
            "114": ("🌧️", "晴のち雨"),
            "115": ("🌨️", "晴のち一時雪"),
            "116": ("🌨️", "晴のち時々雪"),
            "117": ("🌨️", "晴のち雪"),
            "160": ("🌨️", "晴一時雪か雨"),
            "170": ("🌨️", "晴時々雪か雨"),
            "181": ("🌨️", "晴のち雪か雨"),

            "200": ("☁️", "くもり"),
            "201": ("⛅", "曇時々晴"),
            "202": ("🌧️", "曇一時雨"),
            "203": ("🌧️", "曇時々雨"),
            "204": ("🌨️", "曇一時雪"),
            "205": ("🌨️", "曇時々雪"),
            "206": ("🌨️", "曇一時雨か雪"),
            "207": ("🌨️", "曇時々雨か雪"),
            "208": ("⛈️", "曇一時雨か雷雨"),
            "209": ("🌫️", "霧"),
            "210": ("⛅", "曇のち時々晴"),
            "211": ("⛅", "曇のち晴"),
            "212": ("🌧️", "曇のち一時雨"),
            "213": ("🌧️", "曇のち時々雨"),
            "214": ("🌧️", "曇のち雨"),
            "215": ("🌨️", "曇のち一時雪"),
            "216": ("🌨️", "曇のち時々雪"),
            "217": ("🌨️", "曇のち雪"),
            "218": ("🌨️", "曇のち雨か雪"),
            "260": ("🌨️", "曇一時雪か雨"),
            "270": ("🌨️", "曇時々雪か雨"),
            "281": ("🌨️", "曇のち雪か雨"),

            "300": ("🌧️", "雨"),
            "301": ("🌦️", "雨時々晴"),
            "302": ("🌧️", "雨時々止む"),
            "303": ("🌨️", "雨時々雪"),
            "304": ("🌨️", "雨か雪"),
            "306": ("🌧️", "大雨"),
            "309": ("🌨️", "雨一時雪"),
            "311": ("🌦️", "雨のち晴"),
            "313": ("🌧️", "雨のち曇"),
            "314": ("🌨️", "雨のち時々雪"),
            "315": ("🌨️", "雨のち雪"),
            "316": ("🌨️", "雨か雪のち晴"),
            "317": ("🌨️", "雨か雪のち曇"),
            "340": ("🌨️", "雪か雨"),
            "350": ("⛈️", "雨・雷を伴う"),
            "361": ("🌨️", "雪か雨のち晴"),
            "371": ("🌨️", "雪か雨のち曇"),

            "400": ("❄️", "雪"),
            "401": ("🌨️", "雪時々晴"),
            "402": ("❄️", "雪時々止む"),
            "403": ("🌨️", "雪時々雨"),
            "405": ("❄️", "大雪"),
            "407": ("❄️", "暴風雪"),
            "409": ("🌨️", "雪一時雨"),
            "411": ("🌨️", "雪のち晴"),
            "413": ("🌨️", "雪のち曇"),
            "414": ("🌨️", "雪のち雨")
        }

        return weather_codes.get(
            code, ("❔", f"未対応の天気：{code}")
        )

    def format_temp(self, temp):
        if temp == "" or temp is None:
            return "—"
        else:
            return f"{temp}°C"


@ft.control
class WeatherApp(ft.Container):

    def init(self):
        self.expand = True
        self.bgcolor = ft.Colors.BLUE_GREY_50

        url = "https://www.jma.go.jp/bosai/common/const/area.json"
        data = self.get_json(url)

        self.centers = data["centers"]
        self.offices = data["offices"]

        self.area_view = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text(
                    "地域を選択",
                    size=20,
                    weight=ft.FontWeight.BOLD
                )
            ]
        )

        self.weather_view = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text("地域を選択してください", size=20)
            ]
        )

        for center in self.centers.values():
            tiles = []

            for code in center["children"]:
                if code in self.offices:
                    tiles.append(
                        AreaTile(
                            area_name=self.offices[code]["name"],
                            area_code=code,
                            on_click=self.area_clicked
                        )
                    )

            self.area_view.controls.append(
                ft.ExpansionTile(
                    title=ft.Text(center["name"]),
                    controls=tiles
                )
            )

        self.content = ft.Column(
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            controls=[
                ft.Container(
                    bgcolor=ft.Colors.BLUE_800,
                    padding=20,
                    content=ft.Text(
                        "🌤️ 天気予報",
                        size=26,
                        color=ft.Colors.WHITE,
                        weight=ft.FontWeight.BOLD
                    )
                ),
                ft.Row(
                    expand=True,
                    spacing=0,
                    vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                    controls=[
                        ft.Container(
                            width=250,
                            bgcolor=ft.Colors.BLUE_100,
                            padding=15,
                            content=self.area_view
                        ),
                        ft.Container(
                            expand=True,
                            padding=20,
                            content=self.weather_view
                        )
                    ]
                )
            ]
        )

    def area_clicked(self, e):
        code = e.control.data
        print(f"Area clicked with code = {code}")

        self.weather_view.controls.clear()

        try:
            url = (
                "https://www.jma.go.jp/bosai/forecast/"
                f"data/forecast/{code}.json"
            )

            forecast = self.get_json(url)

            self.weather_view.controls.append(
                ft.Text(
                    self.offices[code]["name"],
                    size=28,
                    weight=ft.FontWeight.BOLD
                )
            )

            if len(forecast) > 1:
                weekly = forecast[1]["timeSeries"]

                weather_series = weekly[0]
                temp_series = weekly[1]

                weather_area = weather_series["areas"][0]
                temp_area = temp_series["areas"][0]

                temperatures = {}

                for date, low, high in zip(
                    temp_series["timeDefines"],
                    temp_area["tempsMin"],
                    temp_area["tempsMax"]
                ):
                    temperatures[date[:10]] = (low, high)

                cards = []

                for date, weather_code in zip(
                    weather_series["timeDefines"],
                    weather_area["weatherCodes"]
                ):
                    low, high = temperatures.get(
                        date[:10], ("", "")
                    )

                    cards.append(
                        WeatherCard(
                            forecast_date=date,
                            weather_code=weather_code,
                            min_temp=low,
                            max_temp=high,
                            col={"xs": 6, "md": 4, "lg": 3}
                        )
                    )

                self.weather_view.controls.append(
                    ft.Text("週間天気予報", size=20)
                )

                self.weather_view.controls.append(
                    ft.Text(
                        f"予報地域：{weather_area['area']['name']}"
                        f"　気温地点：{temp_area['area']['name']}",
                        size=13
                    )
                )

                self.weather_view.controls.append(
                    ft.ResponsiveRow(controls=cards)
                )

            series = forecast[0]["timeSeries"][0]

            self.weather_view.controls.append(
                ft.Text("地域別の詳細予報", size=20)
            )

            for area in series["areas"]:
                self.weather_view.controls.append(
                    ft.Text(
                        area["area"]["name"],
                        weight=ft.FontWeight.BOLD
                    )
                )

                for date, weather in zip(
                    series["timeDefines"],
                    area["weathers"]
                ):
                    self.weather_view.controls.append(
                        ft.Text(f"{date[:10]}　{weather}")
                    )

            self.weather_view.controls.append(
                ft.Text("出典：気象庁", size=12)
            )

        except (
            requests.RequestException,
            KeyError,
            IndexError,
            ValueError
        ):
            self.weather_view.controls.append(
                ft.Text("天気予報を取得できませんでした。")
            )

        self.update()

    def get_json(self, url):
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        return res.json()


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT

    weather = WeatherApp()

    page.add(weather)


if __name__ == "__main__":
    ft.run(main)
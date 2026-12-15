import json
from pathlib import Path

import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"
ASSETS_DIR = Path(__file__).parent / "assets"


def load_weather_codes():
    for path in ASSETS_DIR.rglob("*.json"):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            continue
    return {}


WEATHER_CODES = load_weather_codes()


def telop_and_icon(code):
    info = WEATHER_CODES.get(str(code))
    if isinstance(info, list) and len(info) >= 4:
        # 天気コード.json は ["202.svg", "202.svg", "300", "曇時々雨", ...] の形式
        # 0番目がアイコン、3番目が天気テロップ
        return info[3], info[0]
    if isinstance(info, str):
        return info, f"{code}.svg"
    return str(code), f"{code}.svg"


def icon_src(icon_name):
    # weather フォルダごと展開されていても見つけられるようにする
    if (ASSETS_DIR / icon_name).exists():
        return icon_name
    for path in ASSETS_DIR.rglob(icon_name):
        return path.relative_to(ASSETS_DIR).as_posix()
    return icon_name


def get_json(url):
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return response.json()


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = ft.Colors.BLUE_GREY_100
    page.padding = 0
    page.window.width = 1100
    page.window.height = 750
    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY),
        title=ft.Text("天気予報"),
        bgcolor=ft.Colors.INDIGO_900,
        color=ft.Colors.WHITE,
    )

    area_title = ft.Text("地域を選択してください", size=20, weight=ft.FontWeight.BOLD)
    cards = ft.ResponsiveRow(spacing=16, run_spacing=16)
    message = ft.Text("左のリストから地域を選ぶと、1週間の天気予報が表示されます。")

    def make_card(date, code, temp_min, temp_max):
        telop, icon = telop_and_icon(code)
        return ft.Card(
            col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
            content=ft.Container(
                padding=16,
                border_radius=ft.BorderRadius.all(12),
                bgcolor=ft.Colors.WHITE,
                content=ft.Column(
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                    controls=[
                        ft.Text(date, weight=ft.FontWeight.BOLD),
                        ft.Image(src=icon_src(icon), width=80, height=80),
                        ft.Text(telop),
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=4,
                            controls=[
                                ft.Text(
                                    f"{temp_min}°C" if temp_min else "--°C",
                                    color=ft.Colors.BLUE,
                                ),
                                ft.Text("/"),
                                ft.Text(
                                    f"{temp_max}°C" if temp_max else "--°C",
                                    color=ft.Colors.RED,
                                ),
                            ],
                        ),
                    ],
                ),
            ),
        )

    def show_forecast(area_code, area_name):
        area_title.value = f"{area_name}の天気予報"
        message.value = "読み込み中..."
        cards.controls = []
        page.update()

        try:
            data = get_json(FORECAST_URL.format(area_code))
            # data[1] が週間天気予報
            weekly = data[1]["timeSeries"]
            dates = weekly[0]["timeDefines"]
            weather_codes = weekly[0]["areas"][0]["weatherCodes"]
            temps_min = weekly[1]["areas"][0]["tempsMin"]
            temps_max = weekly[1]["areas"][0]["tempsMax"]
        except (requests.RequestException, IndexError, KeyError) as e:
            message.value = f"天気予報を取得できませんでした: {e}"
            page.update()
            return

        message.value = ""
        for i, date in enumerate(dates):
            cards.controls.append(
                make_card(
                    date.split("T")[0],
                    weather_codes[i],
                    temps_min[i],
                    temps_max[i],
                )
            )
        page.update()

    def make_area_list():
        controls = [
            ft.Text("地域を選択", size=16, color=ft.Colors.WHITE),
            ft.Divider(color=ft.Colors.WHITE_24),
        ]
        try:
            area_data = get_json(AREA_URL)
        except requests.RequestException as e:
            controls.append(ft.Text(f"地域リストを取得できませんでした: {e}",
                                    color=ft.Colors.WHITE))
            return controls

        centers = area_data["centers"]
        offices = area_data["offices"]
        for center_code, center in centers.items():
            tiles = []
            for office_code in center["children"]:
                office = offices[office_code]
                tiles.append(
                    ft.ListTile(
                        title=ft.Text(office["name"], color=ft.Colors.WHITE),
                        subtitle=ft.Text(office_code, color=ft.Colors.WHITE_70),
                        on_click=lambda e, code=office_code, name=office["name"]:
                        show_forecast(code, name),
                    )
                )
            controls.append(
                ft.ExpansionTile(
                    title=ft.Text(center["name"], color=ft.Colors.WHITE),
                    subtitle=ft.Text(center_code, color=ft.Colors.WHITE_70),
                    text_color=ft.Colors.WHITE,
                    collapsed_text_color=ft.Colors.WHITE,
                    icon_color=ft.Colors.WHITE,
                    collapsed_icon_color=ft.Colors.WHITE,
                    controls=tiles,
                )
            )
        return controls

    left = ft.Container(
        width=260,
        padding=16,
        bgcolor=ft.Colors.BLUE_GREY_600,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            controls=make_area_list(),
        ),
    )
    right = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=16,
            controls=[area_title, message, cards],
        ),
    )
    page.add(ft.Row(expand=True, spacing=0, controls=[left, right]))

    # 起動時は東京都の予報を表示しておく
    show_forecast("130000", "東京都")


if __name__ == "__main__":
    ft.run(main, assets_dir="assets")

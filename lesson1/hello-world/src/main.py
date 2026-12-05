from dataclasses import field
import math  # [改善] 科学計算（三角関数・対数・平方根・円周率）用にmathモジュールを追加

import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


# [追加] 科学計算ボタン用のスタイルクラスを新設
@ft.control
class ScientificButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_800
    color: ft.Colors = ft.Colors.WHITE


# [追加] 10個の科学計算ボタンのラベル一覧を定義
SCIENTIFIC_LABELS = {
    "x²",
    "x³",
    "√",
    "1/x",
    "ln",
    "log10",
    "sin",
    "cos",
    "tan",
    "π",
}


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 560  # [改善] ボタンを左に2列追加したため、窮屈にならないよう横幅を350→560に拡張
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=32)  # [改善] 桁数が増えた際に見やすいよう文字サイズを調整

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="x²", on_click=self.button_clicked),  # [追加] 2乗ボタン
                        ScientificButton(content="x³", on_click=self.button_clicked),  # [追加] 3乗ボタン
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="√", on_click=self.button_clicked),  # [追加] 平方根ボタン
                        ScientificButton(content="1/x", on_click=self.button_clicked),  # [追加] 逆数ボタン
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="ln", on_click=self.button_clicked),  # [追加] 自然対数ボタン
                        ScientificButton(content="log10", on_click=self.button_clicked),  # [追加] 常用対数ボタン
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="sin", on_click=self.button_clicked),  # [追加] サインボタン
                        ScientificButton(content="cos", on_click=self.button_clicked),  # [追加] コサインボタン
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        ScientificButton(content="tan", on_click=self.button_clicked),  # [追加] タンジェントボタン
                        ScientificButton(content="π", on_click=self.button_clicked),  # [追加] 円周率ボタン
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                if data == ".":
                    self.result.value = "0."  # [改善] 先頭で小数点が押された場合に "0." から始まるよう修正
                else:
                    self.result.value = data
                self.new_operand = False
            elif data == "." and "." in self.result.value:
                pass  # [改善] 小数点の重複入力（1.2.3など）を防止
            else:
                self.result.value = self.result.value + data

        # [追加] 科学計算ボタン押下時の分岐処理
        elif data in SCIENTIFIC_LABELS:
            self.result.value = self.calculate_scientific(data, self.result.value)
            self.new_operand = True

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data == "%":
            try:
                self.result.value = str(self.format_number(float(self.result.value) / 100))  # [改善] %計算結果の桁整形と例外安全化
            except ValueError:
                self.result.value = "Error"
            self.reset()

        elif data == "+/-":
            try:
                val = float(self.result.value)
                if val > 0:
                    self.result.value = "-" + self.result.value
                elif val < 0:
                    self.result.value = str(self.format_number(abs(val)))
            except ValueError:
                self.result.value = "Error"  # [改善] 数値変換できない状態（"Error"表示中など）でのクラッシュを防止

        self.update()

    # [追加] 科学計算10種類を実行するメソッドを新設
    def calculate_scientific(self, func: str, current_str: str) -> str:
        if func == "π":
            return str(round(math.pi, 10))

        try:
            x = float(current_str)
            if func == "x²":
                res = x**2
            elif func == "x³":
                res = x**3
            elif func == "√":
                if x < 0:  # [改善] 負の数の平方根を弾いてError表示にする
                    return "Error"
                res = math.sqrt(x)
            elif func == "1/x":
                if x == 0:  # [改善] 0除算エラーを防止
                    return "Error"
                res = 1 / x
            elif func == "ln":
                if x <= 0:  # [改善] 真数条件（x > 0）を満たさない場合にError表示にする
                    return "Error"
                res = math.log(x)
            elif func == "log10":
                if x <= 0:  # [改善] 真数条件（x > 0）を満たさない場合にError表示にする
                    return "Error"
                res = math.log10(x)
            elif func == "sin":
                res = math.sin(math.radians(x))  # [改善] 度数法（°）からラジアンへ変換して計算
            elif func == "cos":
                res = math.cos(math.radians(x))  # [改善] 度数法（°）からラジアンへ変換して計算
            elif func == "tan":
                if math.cos(math.radians(x)) == 0:  # [改善] tan(90°)などの未定義値をError表示にする
                    return "Error"
                res = math.tan(math.radians(x))
            else:
                return "Error"

            if math.isnan(res) or math.isinf(res):
                return "Error"

            res = round(res, 10)
            return str(self.format_number(res))
        except (ValueError, ZeroDivisionError, OverflowError):
            return "Error"

    def format_number(self, num):
        if isinstance(num, float) and num.is_integer():
            return int(num)
        return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return str(self.format_number(operand1 + operand2))  # [改善] 戻り値を文字列に統一

        elif operator == "-":
            return str(self.format_number(operand1 - operand2))

        elif operator == "*":
            return str(self.format_number(operand1 * operand2))

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return str(self.format_number(operand1 / operand2))

        return str(self.format_number(operand2))

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
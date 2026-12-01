#!/usr/bin/env python3
"""Generuje HTML e-maily (varianta 1 a 2) pro Vino Matey.

Použití:
  python3 build.py                       # náhled s lokálními obrázky (images/...)
  python3 build.py https://example.cz/vanoce   # verze k odeslání s veřejnou URL obrázků

Odkaz na objednávkový formulář se nastavuje v FORM_URL.
"""
import sys

# "cid" = obrázky jako vložené přílohy (att0 hlavička, att1 sklenka, att2 pata)
ARG = sys.argv[1] if len(sys.argv) > 1 else ""
IMG_BASE = "images" if not ARG or ARG == "cid" else ARG.rstrip("/") + "/images"
CID_STD = {"hlavicka": "cid:att0", "sklenka": "cid:att1", "pata": "cid:att2"}
CID_BG = {"hlavicka": "cid:att0", "pata": "cid:att1", "pozadi": "cid:att2"}
FORM_URL = ""  # TODO: doplnit odkaz na objednávkový formulář od klientky

VARIANTS = {
    "varianta-1": dict(
        bg="#FDF4E8", wine="#7F0A2B", text="#2E2522", rule="#C9A3A8",
        star="#B07A3C", box_radius="0", box_border="#9E5A66",
        head_h=133,   # 232 * 600/1024
        foot_h=144,   # 246 * 600/1024
        glass_w=260, glass_h=152, glass=False,
    ),
    "varianta-2": dict(
        bg="#FCF2E7", wine="#7F0A2B", text="#3A2E2B", rule="#D6B3B8",
        star="#A0673A", box_radius="14px", box_border="#B98390",
        head_h=132,   # 226 * 600/1024
        foot_h=128,   # 218 * 600/1024
        glass_w=260, glass_h=144, glass=False,
    ),
    # varianta 2 s hlavičkou: réva (var. 2) + zasněžená vinice s cestou (var. 1)
    "varianta-2c": dict(
        bg="#FCF2E7", wine="#7F0A2B", text="#3A2E2B", rule="#D6B3B8",
        star="#A0673A", box_radius="0", box_border="#B98390",
        head_h=132, foot_h=128, glass=False,
    ),
    # varianta 2 s akvarelovým pozadím, bez sklenky
    "varianta-2b": dict(
        bg="#FCF2E7", wine="#7F0A2B", text="#3A2E2B", rule="#C9A3A8",
        star="#A0673A", box_radius="0", box_border="#B98390",
        head_h=132, foot_h=128, glass=False, bg_image=True,
    ),
}

SERIF = "'EB Garamond', Garamond, Georgia, 'Times New Roman', serif"
DISPLAY = "'Cormorant Garamond', 'EB Garamond', Garamond, Georgia, serif"

CREMANTS = [
    ("Brut", "Lahodný, plný a elegantní Crémant s&nbsp;krásným perlením. Jeho chuť se postupně rozvíjí a&nbsp;zanechává příjemně dlouhý, harmonický dojem."),
    ("Brut Zéro", "V&nbsp;chuti dokonale suchý Crémant s&nbsp;dlouhým aromatickým dozníváním a&nbsp;lahodným závěrem. Bez přidané síry, což mu dodává lehkost a&nbsp;rovnováhu."),
    ("Brut Rosé", "Jemně ovocný Crémant ze 100% Pinot Noir s&nbsp;vůní jahod a&nbsp;červeného ovoce, svěží chutí a&nbsp;elegantním perlením. Výrazný a&nbsp;živý charakter."),
    ("Brut Prestige", "Komplexnější a&nbsp;strukturovaný Crémant s&nbsp;bohatší aromatikou, jemnou mineralitou a&nbsp;příjemně dlouhou, lehce slanou dochutí."),
]


def rule(v):
    return f'''<tr><td align="center" style="padding:22px 0 20px 0;">
  <table role="presentation" cellpadding="0" cellspacing="0" border="0" width="200"><tr>
    <td height="1" style="height:1px;line-height:1px;font-size:1px;background:{v['rule']};">&nbsp;</td>
  </tr></table>
</td></tr>'''


def h2(v, txt, align="center", size=30, pad="0 24px 10px 24px"):
    return (f'<h2 style="margin:0;padding:{pad};font-family:{DISPLAY};font-style:italic;'
            f'font-weight:600;font-size:{size}px;line-height:1.15;color:{v["wine"]};text-align:{align};">{txt}</h2>')


def p(v, txt, align="left", pad="0 0 12px 0", size=16):
    return (f'<p style="margin:0;padding:{pad};font-family:{SERIF};font-size:{size}px;'
            f'line-height:1.5;color:{v["text"]};text-align:{align};">{txt}</p>')


def cremant_cols(v):
    """Crémanty do kříže: mřížka 2×2, dělicí čáry tvoří kříž."""
    line = f"1px solid {v['rule']}"
    def cell(i):
        name, desc = CREMANTS[i]
        b = ""
        if i in (0, 2): b += f"border-right:{line};"
        if i in (0, 1): b += f"border-bottom:{line};"
        pad = "6px 22px 18px 22px" if i < 2 else "18px 22px 6px 22px"
        return f'''<td width="50%" valign="top" style="width:50%;padding:{pad};text-align:center;{b}">
      <p style="margin:0 0 8px 0;font-family:{DISPLAY};font-style:italic;font-weight:600;font-size:21px;line-height:1.15;color:{v['wine']};">Crémant d’Alsace<br>{name}</p>
      <p style="margin:0;font-family:{SERIF};font-size:15px;line-height:1.45;color:{v['text']};">{desc}</p>
    </td>'''
    return ('<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="width:100%;table-layout:fixed;border-collapse:collapse;">\n'
            f'<tr>\n{cell(0)}\n{cell(1)}\n</tr>\n<tr>\n{cell(2)}\n{cell(3)}\n</tr>\n</table>')


def build(key, v):
    cid = CID_BG if v.get("bg_image") else CID_STD
    img = (lambda n: cid[n]) if ARG == "cid" else (lambda n: f"{IMG_BASE}/{key}-{n}.jpg")
    def link(txt, style):
        return f'<a href="{FORM_URL}" style="{style}">{txt}</a>' if FORM_URL else f'<span style="{style}">{txt}</span>'
    if v.get("glass", True):
        tabule = f'''<!-- K vánoční tabuli -->
<tr><td style="padding:0 0 0 0;font-size:0;">
<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td width="340" valign="top"><![endif]-->
<div class="col2" style="display:inline-block;vertical-align:top;width:100%;max-width:340px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
    <td class="pad" style="padding:6px 0 0 48px;">
      {h2(v, "K vánoční tabuli", align="left", size=34, pad="0 0 12px 0")}
      {p(v, "Rádi bychom vám doporučili také <strong>Riesling Les Chapelles</strong>, který bude krásným společníkem ke slavnostnímu menu. Jeho svěžest, elegance a&nbsp;minerální charakter se skvěle doplňují s&nbsp;rybami i&nbsp;dalšími svátečními pokrmy.", pad="0")}
    </td>
  </tr></table>
</div>
<!--[if mso]></td><td width="260" valign="top"><![endif]-->
<div class="col2" style="display:inline-block;vertical-align:top;width:100%;max-width:260px;text-align:center;">
  <img class="glass" src="{img('sklenka')}" width="{v['glass_w']}" height="{v['glass_h']}" alt="" style="display:block;width:100%;max-width:{v['glass_w']}px;height:auto;border:0;">
</div>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>

'''
    else:
        tabule = f'''<!-- K vánoční tabuli -->
<tr><td class="pad" style="padding:6px 48px 0 48px;">
  {h2(v, "K vánoční tabuli", align="left", size=34, pad="0 0 12px 0")}
  {p(v, "Rádi bychom vám doporučili také <strong>Riesling Les Chapelles</strong>, který bude krásným společníkem ke slavnostnímu menu. Jeho svěžest, elegance a&nbsp;minerální charakter se skvěle doplňují s&nbsp;rybami i&nbsp;dalšími svátečními pokrmy.", pad="0")}
</td></tr>
'''
    if v.get("bg_image"):
        bgurl = img("pozadi")
        mid_open = (f'<tr><td background="{bgurl}" bgcolor="{v["bg"]}" valign="top" '
                    f'style="background-color:{v["bg"]};background-image:url(\'{bgurl}\');'
                    f'background-repeat:no-repeat;background-position:center top;background-size:100% auto;">\n'
                    f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">')
        mid_close = '</table>\n</td></tr>'
    else:
        mid_open = mid_close = ""
    return f'''<!DOCTYPE html>
<html lang="cs" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="x-apple-disable-message-reformatting">
<meta name="color-scheme" content="light">
<meta name="supported-color-schemes" content="light">
<title>Vino Matey – Vánoční nabídka</title>
<!--[if !mso]><!-->
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,500;1,600&family=EB+Garamond:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<!--<![endif]-->
<!--[if mso]><style>* {{ font-family: Georgia, serif !important; }}</style><![endif]-->
<style>
  body {{ margin:0; padding:0; background:{v['bg']}; }}
  a {{ color:{v['wine']}; }}
  @media screen and (max-width:620px) {{
    .wrap {{ width:100% !important; }}
    .pad {{ padding-left:20px !important; padding-right:20px !important; }}
    .col2 {{ max-width:100% !important; }}
    .glass {{ margin:0 auto !important; }}
  }}
</style>
</head>
<body style="margin:0;padding:0;background:{v['bg']};">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:{v['bg']};">Vánoční výběr z našeho sklepa – Crémanty Domaine Valentin Zusslin a Riesling Les Chapelles. Objednávky do 11. 12. 2026.&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;&#847;&zwnj;&nbsp;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background:{v['bg']};">
<tr><td align="center" style="padding:0;">
<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:600px;background:{v['bg']};">

<!-- Hlavička -->
<tr><td style="padding:0;line-height:0;">
  <img src="{img('hlavicka')}" width="600" height="{v['head_h']}" alt="VINO MATEY" style="display:block;width:100%;max-width:600px;height:auto;border:0;">
</td></tr>

{mid_open}
<!-- Oslovení -->
<tr><td class="pad" style="padding:4px 48px 0 48px;">
  {h2(v, "Naši milí přátelé,", align="left", size=34, pad="0 0 12px 0")}
  {p(v, "rok se pomalu chýlí ke konci a&nbsp;my si při pohledu zpět uvědomujeme, kolik krásných setkání, společných přípitků a&nbsp;milých okamžiků nám přinesl. Moc nás těší, že jste byli i&nbsp;letos jeho součástí a&nbsp;že s&nbsp;vámi můžeme sdílet naši radost z&nbsp;dobrého vína.")}
  {p(v, "Teď už se těšíme na adventní čas, chvíle s&nbsp;našimi blízkými, slavnostně prostřené stoly a&nbsp;vše, co k&nbsp;Vánocům neodmyslitelně patří. A&nbsp;protože k&nbsp;takovým okamžikům dobré víno zkrátka patří, připravili jsme pro vás opět výběr toho nejlepšího z&nbsp;našeho sklepa.", pad="0")}
</td></tr>

{rule(v)}

<!-- Crémanty -->
<tr><td class="pad" style="padding:0 28px;">
  {h2(v, "Na slavnostní přípitek a&nbsp;silvestrovské oslavy", size=30, pad="0 0 12px 0")}
  {p(v, "Naše srdce si dlouhodobě získávají Crémanty z&nbsp;alsaského <strong>Domaine Valentin Zusslin</strong>. Jsou krásnou alternativou k&nbsp;Champagne a&nbsp;skvěle se hodí nejen na slavnostní přípitek, ale i&nbsp;k&nbsp;celému večeru. Letos vám nabízíme hned čtyři podoby:", align="center", pad="0 0 18px 0")}
</td></tr>
<tr><td align="center" class="pad" style="padding:0 40px;">
{cremant_cols(v)}
</td></tr>

{rule(v)}

{tabule}
<!-- Nabídka -->
<tr><td class="pad" style="padding:22px 40px 0 40px;">
  {p(v, f'Veškerou aktuálně dostupnou nabídku najdete v&nbsp;našem {link("objednávkovém formuláři", "color:" + v["wine"] + (";text-decoration:underline;" if FORM_URL else ";"))}. Pokud si chcete doplnit domácí zásoby, potěšit někoho blízkého lahví dobrého vína nebo si připravit něco výjimečného na sváteční stůl, budeme moc rádi, když si z&nbsp;naší nabídky vyberete.', align="center", pad="0")}
</td></tr>

<!-- Termín -->
<tr><td align="center" class="pad" style="padding:20px 40px 0 40px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;">
    <tr>
      <td height="12" style="height:12px;font-size:0;line-height:0;border-bottom:1px solid {v['box_border']};">&nbsp;</td>
      <td width="44" rowspan="2" align="center" valign="middle" style="width:44px;font-family:Georgia,serif;font-size:22px;line-height:24px;color:{v['star']};">&#10043;</td>
      <td height="12" style="height:12px;font-size:0;line-height:0;border-bottom:1px solid {v['box_border']};">&nbsp;</td>
    </tr>
    <tr>
      <td height="12" style="height:12px;font-size:0;line-height:0;border-left:1px solid {v['box_border']};">&nbsp;</td>
      <td height="12" style="height:12px;font-size:0;line-height:0;border-right:1px solid {v['box_border']};">&nbsp;</td>
    </tr>
    <tr><td colspan="3" align="center" style="padding:6px 16px 18px 16px;border:1px solid {v['box_border']};border-top:0;">
      {link("Objednávky nám, prosím, zašlete do 11.&nbsp;12.&nbsp;2026.", f"font-family:{DISPLAY};font-style:italic;font-weight:600;font-size:26px;line-height:1.25;font-variant-numeric:lining-nums;color:{v['wine']};text-decoration:none;")}
    </td></tr>
  </table>
</td></tr>

<!-- Poděkování a podpis -->
<tr><td class="pad" style="padding:24px 40px 0 40px;">
  {p(v, "Děkujeme vám za vaši přízeň, důvěru a&nbsp;všechna milá setkání během celého roku. Přejeme vám krásný adventní čas, pohodové Vánoce plné radosti a&nbsp;příjemných chvil s&nbsp;těmi, na kterých vám záleží.", align="center", pad="0 0 16px 0")}
  <p style="margin:0;font-family:{SERIF};font-style:italic;font-size:17px;line-height:1.5;color:{v['text']};text-align:center;">Se srdečnými pozdravy,</p>
  <p style="margin:0;font-family:{SERIF};font-style:italic;font-size:18px;line-height:1.5;color:{v['wine']};text-align:center;">Kristýna, Magdalena, Tomáš a&nbsp;Vojtěch</p>
</td></tr>

{mid_close}
<!-- Pata -->
<tr><td style="padding:0;line-height:0;">
  <img src="{img('pata')}" width="600" height="{v['foot_h']}" alt="" style="display:block;width:100%;max-width:600px;height:auto;border:0;">
</td></tr>

</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</body>
</html>
'''


if __name__ == "__main__":
    for key, v in VARIANTS.items():
        out = f"{key}-cid.html" if ARG == "cid" else f"{key}.html"
        with open(out, "w", encoding="utf-8") as f:
            f.write(build(key, v))
        print("ok", key, "IMG_BASE =", IMG_BASE)

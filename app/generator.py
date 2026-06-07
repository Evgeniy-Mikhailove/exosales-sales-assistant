from __future__ import annotations

import html
import json
import re
import textwrap
import zipfile
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = ROOT / "output"


@dataclass
class DealInput:
    client_name: str
    company: str
    role: str
    channel: str
    product_context: str
    source_text: str
    next_contact: str


@dataclass
class DealPackage:
    package_id: str
    client_name: str
    company: str
    crm_summary: str
    follow_up: str
    next_action: str
    manager_hint: str
    presentation_points: list[str]
    presentation_path: str
    payload_path: str
    blocks_path: str


PROGRAMS = [
    {
        "name": "ExoSales / ЭкзоПродажи",
        "keywords": ["exosales", "экзопродажи", "отдел продаж", "crm", "follow-up", "next action"],
        "url": "https://example.local/exosales",
        "value": "ускорить фиксацию контакта, подготовку follow-up и контроль следующего действия",
    },
    {
        "name": "AI-интеграция в отдел продаж",
        "keywords": ["ai", "ии", "интеграция", "менеджер", "роп", "продаж"],
        "url": "https://example.local/sales-ai",
        "value": "проверить пользу AI-модулей на обезличенных примерах без CRM-интеграции",
    },
]


def load_demo_input() -> DealInput:
    demo_path = ROOT / "data" / "demo" / "demo_payload.json"
    data = json.loads(demo_path.read_text(encoding="utf-8"))
    return DealInput(**data)


def build_package(raw: dict[str, Any] | DealInput, output_root: Path | None = None) -> DealPackage:
    if isinstance(raw, DealInput):
        deal = raw
    else:
        deal = DealInput(
            client_name=clean_field(raw.get("client_name"), "Александр"),
            company=clean_field(raw.get("company"), "B2B-сервис"),
            role=clean_field(raw.get("role"), "РОП"),
            channel=clean_field(raw.get("channel"), "Telegram"),
            product_context=clean_field(raw.get("product_context"), ""),
            source_text=clean_field(raw.get("source_text"), ""),
            next_contact=clean_field(raw.get("next_contact"), "сегодня до 18:00"),
        )

    source = normalize_spaces(deal.source_text)
    product = detect_program(f"{deal.product_context}\n{source}")
    needs = extract_needs(source)
    pains = extract_pains(source)
    next_action = build_next_action(deal, pains)
    crm = build_crm_summary(deal, needs, pains, next_action)
    follow_up = build_follow_up(deal, product, needs, pains, next_action)
    manager_hint = build_manager_hint(pains)
    presentation_points = build_presentation_points(deal, product, needs, pains, next_action)

    package_id = datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir = (output_root or OUTPUT_ROOT) / package_id
    out_dir.mkdir(parents=True, exist_ok=True)

    blocks_text = format_blocks(crm, follow_up, next_action, manager_hint)
    blocks_path = out_dir / "crm_followup_blocks.txt"
    payload_path = out_dir / "payload.json"
    pptx_path = out_dir / "exosales_meeting_package.pptx"

    blocks_path.write_text(blocks_text, encoding="utf-8")
    payload = {
        "input": asdict(deal),
        "crm_summary": crm,
        "follow_up": follow_up,
        "next_action": next_action,
        "manager_hint": manager_hint,
        "presentation_points": presentation_points,
    }
    payload_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    create_pptx(pptx_path, deal, product, crm, follow_up, next_action, presentation_points)

    return DealPackage(
        package_id=package_id,
        client_name=deal.client_name,
        company=deal.company,
        crm_summary=crm,
        follow_up=follow_up,
        next_action=next_action,
        manager_hint=manager_hint,
        presentation_points=presentation_points,
        presentation_path=str(pptx_path.relative_to(ROOT)).replace("\\", "/"),
        payload_path=str(payload_path.relative_to(ROOT)).replace("\\", "/"),
        blocks_path=str(blocks_path.relative_to(ROOT)).replace("\\", "/"),
    )


def clean_field(value: Any, fallback: str) -> str:
    value = str(value or "").strip()
    return value if value else fallback


def normalize_spaces(text: str) -> str:
    return re.sub(r"\s+", " ", str(text or "")).strip()


def detect_program(text: str) -> dict[str, str]:
    low = text.lower()
    for program in PROGRAMS:
        if any(keyword.lower() in low for keyword in program["keywords"]):
            return program
    return PROGRAMS[0]


def extract_needs(text: str) -> list[str]:
    rules = [
        (r"follow.?up|фоллоу|сообщ", "быстро готовить follow-up после разговора"),
        (r"crm|срм|коммент", "фиксировать понятное CRM-резюме для РОПа"),
        (r"next action|следующ", "назначать следующий шаг, срок и ответственного"),
        (r"роп|руковод", "дать РОПу видимость качества сделки"),
        (r"презентац|кп|коммерчес", "готовить материалы после диагностики без ручного копипаста"),
    ]
    found = [label for pattern, label in rules if re.search(pattern, text, re.I)]
    return found or ["быстрее превращать контакт с клиентом в управляемую сделку"]


def extract_pains(text: str) -> list[str]:
    rules = [
        (r"долго|медлен|час|минут", "много времени уходит на ручную фиксацию итогов"),
        (r"завис|теря|пропад", "сделки зависают после фразы клиента «пришлите информацию»"),
        (r"формаль|пуст|кто как", "CRM заполняется формально и не помогает управлять воронкой"),
        (r"нет следующ|без next|размыт", "следующее действие часто не зафиксировано"),
        (r"безопас|доступ|база|персональ", "пилот нужно проводить без доступа к базе и персональным данным"),
    ]
    found = [label for pattern, label in rules if re.search(pattern, text, re.I)]
    return found or ["ручная рутина снижает скорость реакции после контакта"]


def build_next_action(deal: DealInput, pains: list[str]) -> str:
    safety = " на обезличенном примере" if any("персональ" in item or "баз" in item for item in pains) else ""
    return f"Провести тест-драйв ExoSales{ safety }: собрать CRM-резюме и follow-up, затем вернуться к решению {deal.next_contact}."


def build_crm_summary(deal: DealInput, needs: list[str], pains: list[str], next_action: str) -> str:
    parts = [
        f"{deal.client_name}, {deal.role}, {deal.company}.",
        f"Запрос: {', '.join(needs[:3])}.",
        f"Боли: {', '.join(pains[:2])}.",
        "Формат пилота: без CRM-интеграции, без клиентской базы, на обезличенных примерах.",
        f"Следующий шаг: {next_action}",
    ]
    return " ".join(parts)


def build_follow_up(
    deal: DealInput,
    product: dict[str, str],
    needs: list[str],
    pains: list[str],
    next_action: str,
) -> str:
    need_line = "; ".join(needs[:3])
    pain_line = "; ".join(pains[:2])
    return textwrap.dedent(
        f"""\
        {deal.client_name}, добрый день!

        Зафиксировал итог нашего разговора по пилоту ExoSales.
        Главный запрос: {need_line}.

        Сейчас узкое место выглядит так: {pain_line}. Поэтому предлагаю не начинать с большой CRM-интеграции, а проверить пользу на коротком тест-драйве 3-7 дней.

        Что будет на выходе пилота:
        -CRM-резюме после контакта
        -готовый follow-up клиенту
        -next action для менеджера
        -понятная картина для РОПа

        Следующий шаг: {next_action}

        Если ок, пришлите один обезличенный пример контакта, и я покажу результат на нём.
        """
    ).strip()


def build_manager_hint(pains: list[str]) -> str:
    if any("персональ" in item or "баз" in item for item in pains):
        return "Начать с обезличенного примера и явно проговорить границы: бот не хранит базу и не отправляет сообщения клиентам сам."
    if any("CRM" in item for item in pains):
        return "Сделать акцент на качестве CRM-комментария: РОП должен видеть не статус, а суть сделки и следующий шаг."
    return "Не продавать сложную интеграцию. Сначала показать быстрый результат на одном контакте."


def build_presentation_points(
    deal: DealInput,
    product: dict[str, str],
    needs: list[str],
    pains: list[str],
    next_action: str,
) -> list[str]:
    return [
        f"Клиент: {deal.client_name}, {deal.role}, {deal.company}",
        f"Задача: {', '.join(needs[:3])}",
        f"Боль: {', '.join(pains[:2])}",
        "Решение: ExoSales как AI-экзоскелет менеджера продаж",
        "Формат: пилот 3-7 дней без CRM-доступов и клиентской базы",
        f"Следующий шаг: {next_action}",
    ]


def format_blocks(crm: str, follow_up: str, next_action: str, manager_hint: str) -> str:
    return textwrap.dedent(
        f"""\
        БЛОК 1 - CRM-РЕЗЮМЕ
        {crm}

        ----------
        БЛОК 2 - СООБЩЕНИЕ КЛИЕНТУ
        {follow_up}

        ----------
        БЛОК 3 - NEXT ACTION
        {next_action}

        ----------
        БЛОК 4 - ПОДСКАЗКА МЕНЕДЖЕРУ
        {manager_hint}
        """
    ).strip()


def create_pptx(
    target: Path,
    deal: DealInput,
    product: dict[str, str],
    crm: str,
    follow_up: str,
    next_action: str,
    points: list[str],
) -> None:
    slides = [
        ("ExoSales / ЭкзоПродажи", "AI-экзоскелет отдела продаж\nГотовый пакет после контакта с клиентом"),
        ("Контекст клиента", "\n".join(points[:3])),
        ("Решение ExoSales", "\n".join(points[3:5])),
        ("CRM-резюме", crm),
        ("Follow-up клиенту", follow_up),
        ("Next action", next_action),
    ]
    pptx = MinimalPptx(slides)
    pptx.write(target)


class MinimalPptx:
    """Small stdlib-only PPTX writer for demo decks."""

    def __init__(self, slides: list[tuple[str, str]]):
        self.slides = slides

    def write(self, target: Path) -> None:
        target.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            self._write_static_parts(z)
            for idx, (title, body) in enumerate(self.slides, start=1):
                z.writestr(f"ppt/slides/slide{idx}.xml", self._slide_xml(title, body))
                z.writestr(
                    f"ppt/slides/_rels/slide{idx}.xml.rels",
                    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>',
                )
            z.writestr("ppt/presentation.xml", self._presentation_xml())
            z.writestr("ppt/_rels/presentation.xml.rels", self._presentation_rels_xml())
            z.writestr("[Content_Types].xml", self._content_types_xml())

    def _write_static_parts(self, z: zipfile.ZipFile) -> None:
        z.writestr(
            "_rels/.rels",
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
            "</Relationships>",
        )
        z.writestr("docProps/core.xml", self._core_xml())
        z.writestr("docProps/app.xml", self._app_xml())

    def _slide_xml(self, title: str, body: str) -> str:
        body_lines = [line.strip() for line in body.splitlines() if line.strip()]
        body_text = "\n".join(body_lines)
        return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:cSld>
    <p:bg><p:bgPr><a:solidFill><a:srgbClr val="071019"/></a:solidFill></p:bgPr></p:bg>
    <p:spTree>
      <p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>
      <p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>
      {self._shape(2, 520000, 470000, 8120000, 850000, title, 3600, "55FFB8", True)}
      {self._shape(3, 700000, 1500000, 7600000, 4200000, body_text, 1800, "EEF6FF", False)}
      {self._shape(4, 700000, 6100000, 7800000, 420000, "ExoSales - локальный пилот без CRM-доступов и клиентской базы", 1100, "9FB2C8", False)}
    </p:spTree>
  </p:cSld>
  <p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>
</p:sld>'''

    def _shape(
        self,
        sid: int,
        x: int,
        y: int,
        cx: int,
        cy: int,
        text: str,
        size: int,
        color: str,
        bold: bool,
    ) -> str:
        paragraphs = "".join(self._paragraph(line, size, color, bold) for line in text.splitlines())
        return f'''<p:sp>
  <p:nvSpPr><p:cNvPr id="{sid}" name="Text {sid}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
  <p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/><a:ln><a:noFill/></a:ln></p:spPr>
  <p:txBody><a:bodyPr wrap="square"><a:normAutofit fontScale="80000" lnSpcReduction="12000"/></a:bodyPr><a:lstStyle/>{paragraphs}</p:txBody>
</p:sp>'''

    def _paragraph(self, text: str, size: int, color: str, bold: bool) -> str:
        safe = escape(text)
        b = "1" if bold else "0"
        return f'''<a:p><a:r><a:rPr lang="ru-RU" sz="{size}" b="{b}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:rPr><a:t>{safe}</a:t></a:r><a:endParaRPr lang="ru-RU" sz="{size}"/></a:p>'''

    def _presentation_xml(self) -> str:
        slide_ids = "".join(
            f'<p:sldId id="{255 + idx}" r:id="rId{idx}"/>' for idx in range(1, len(self.slides) + 1)
        )
        return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">
  <p:sldIdLst>{slide_ids}</p:sldIdLst>
  <p:sldSz cx="9144000" cy="6858000" type="screen4x3"/>
  <p:notesSz cx="6858000" cy="9144000"/>
</p:presentation>'''

    def _presentation_rels_xml(self) -> str:
        rels = "".join(
            f'<Relationship Id="rId{idx}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{idx}.xml"/>'
            for idx in range(1, len(self.slides) + 1)
        )
        return (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f"{rels}</Relationships>"
        )

    def _content_types_xml(self) -> str:
        overrides = "".join(
            f'<Override PartName="/ppt/slides/slide{idx}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
            for idx in range(1, len(self.slides) + 1)
        )
        return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
  {overrides}
</Types>'''

    def _core_xml(self) -> str:
        now = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
        return f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:title>ExoSales</dc:title>
  <dc:creator>Evgeniy Mikhailov + AI</dc:creator>
  <dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified>
</cp:coreProperties>'''

    def _app_xml(self) -> str:
        return '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>ExoSales</Application>
  <Slides>6</Slides>
</Properties>'''


def html_escape(value: str) -> str:
    return html.escape(value or "", quote=True)

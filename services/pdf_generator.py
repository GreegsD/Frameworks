import os

from fpdf import FPDF


def generate_services_report(
    filename: str, report_title: str, services_list: list
) -> str:
    pdf = FPDF()
    pdf.add_page()

    # Заголовок документа
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, report_title, ln=True, align="C")
    pdf.ln(10)

    # Таблиця / Список послуг готелю
    pdf.set_font("Arial", "", 12)
    for service in services_list:
        # Використовуємо поля твоїх послуг: name, price, in_stock
        status_text = "Available" if service.in_stock else "Not Available"
        line = (
            f"Service: {service.name} | Price: ${service.price} | Status: {status_text}"
        )
        pdf.cell(0, 10, line, ln=True)

    filepath = f"./{filename}"
    pdf.output(filepath)

    return filepath

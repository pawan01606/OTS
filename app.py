from flask import Flask, render_template, request, send_file
import pdfkit, os
from datetime import datetime

app = Flask(__name__)

# path for wkhtmltopdf on Windows
PDFKIT_CONFIG = pdfkit.configuration(
    wkhtmltopdf=r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
)

@app.route('/')
def form():
    return render_template('form.html')

@app.route('/generate', methods=['POST'])
def generate():
    # collect data from form
    data = {
        'branch': request.form.get('branch'),
        'region': request.form.get('region'),
        'account_no': request.form.get('account_no'),
        'borrower_name': request.form.get('borrower_name'),
        'settlement_amount': request.form.get('settlement_amount'),
        'total_sacrifice': request.form.get('total_sacrifice'),
        'write_off': request.form.get('write_off'),
        'waiver': request.form.get('waiver'),
        'today': datetime.now().strftime("%d-%m-%Y")
    }

    # render HTML template with data
    rendered = render_template('ots_template.html', **data)

    os.makedirs('generated', exist_ok=True)
    pdf_path = os.path.join('generated', f"OTS_{data['borrower_name']}.pdf")

    pdfkit.from_string(rendered, pdf_path, configuration=PDFKIT_CONFIG)
    return send_file(pdf_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)

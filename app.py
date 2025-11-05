from flask import Flask, render_template, request, send_file, url_for, redirect
import pdfkit
import tempfile
import os
from datetime import datetime

app = Flask(__name__)

# If wkhtmltopdf is not in PATH, set config with full path:
# For example on Windows: r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"
WKHTMLTOPDF_PATH = os.environ.get("WKHTMLTOPDF_PATH", None)
PDFKIT_CONFIG = None
if WKHTMLTOPDF_PATH:
    PDFKIT_CONFIG = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)

def calculate_basic(data):
    # ensure numeric conversions with defaults
    def to_float(x): 
        try: return float(x)
        except: return 0.0

    op = to_float(data.get('outstanding_principal', 0))
    ai = to_float(data.get('accrued_interest', 0))
    lc = to_float(data.get('legal_charges', 0))
    settlement_percent = to_float(data.get('settlement_percent', 0))

    total_notional = op + ai + lc
    settlement_amount = round(total_notional * settlement_percent / 100.0, 2)
    discount_amount = round(total_notional - settlement_amount, 2)

    return {
        'outstanding_principal': op,
        'accrued_interest': ai,
        'legal_charges': lc,
        'total_notional': round(total_notional, 2),
        'settlement_percent': settlement_percent,
        'settlement_amount': settlement_amount,
        'discount_amount': discount_amount
    }

@app.route('/', methods=['GET', 'POST'])
def form():
    if request.method == 'POST':
        payload = request.form.to_dict()
        calc = calculate_basic(payload)
        payload.update(calc)
        # put timestamp
        payload['generated_at'] = datetime.now().strftime('%d-%m-%Y %H:%M')
        # render PDF from template and offer download
        html = render_template('ots_template.html', data=payload)
        tmp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
        tmp_pdf.close()
        options = {
            'page-size': 'A4',
            'encoding': "UTF-8",
            'margin-top': '10mm',
            'margin-bottom': '10mm',
            'margin-left': '10mm',
            'margin-right': '10mm',
        }
        if PDFKIT_CONFIG:
            pdfkit.from_string(html, tmp_pdf.name, options=options, configuration=PDFKIT_CONFIG)
        else:
            pdfkit.from_string(html, tmp_pdf.name, options=options)
        return send_file(tmp_pdf.name, as_attachment=True, download_name=f"OTS_Proposal_{payload.get('account_no','')}.pdf")
    else:
        # GET → show form
        return render_template('form.html')

@app.route('/preview', methods=['POST'])
def preview():
    # optional: preview calculation as JSON (not used in minimal UI)
    payload = request.form.to_dict()
    calc = calculate_basic(payload)
    payload.update(calc)
    return render_template('ots_template.html', data=payload)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))

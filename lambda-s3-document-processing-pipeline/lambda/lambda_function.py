import boto3
import hashlib

s3 = boto3.client("s3")

OUTPUT_BUCKET = "lambda-output-bucket-12112211" 


def lambda_handler(event, context):
    record = event["Records"][0]
    input_bucket = record["s3"]["bucket"]["name"]
    input_key = record["s3"]["object"]["key"]

    # Only process .txt files
    if not input_key.lower().endswith(".txt"):
        print("Skipping non-txt file")
        return

    

    # ---------- code below will NOT run ----------
    file_hash = hashlib.md5(
        f"{input_bucket}/{input_key}".encode()
    ).hexdigest()

    txt_obj = s3.get_object(Bucket=input_bucket, Key=input_key)
    text_content = txt_obj["Body"].read().decode("utf-8")

    pdf_content = create_simple_pdf(text_content)

    output_key = f"processed/{file_hash}.pdf"

    s3.put_object(
        Bucket=OUTPUT_BUCKET,
        Key=output_key,
        Body=pdf_content,
        ContentType="application/pdf"
    )

    print(f"PDF created: {output_key}")


def create_simple_pdf(text):
    text = (
        text.replace("\\", "\\\\")
            .replace("(", "\\(")
            .replace(")", "\\)")
    )

    lines = text.split("\n")
    y = 750
    content_stream = ""

    for line in lines:
        content_stream += f"1 0 0 1 50 {y} Tm ({line}) Tj\n"
        y -= 14

    pdf = f"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792]
/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length {len(content_stream)} >>
stream
BT
/F1 12 Tf
{content_stream}
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f
0000000010 00000 n
0000000061 00000 n
0000000116 00000 n
0000000227 00000 n
0000000400 00000 n
trailer
<< /Root 1 0 R /Size 6 >>
startxref
470
%%EOF
"""
    return pdf.encode("utf-8")


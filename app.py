        mimetype="text/plain; charset=utf-8"
    )


@app.route("/export/<file_format>", methods=["POST"])
def export_file(file_format):
    data = request.get_json(silent=True) or {}
    content = data.get("content", "")
    filename = secure_filename(data.get("filename", "uniteaa-answer"))

    if file_format == "txt":
        buffer = io.BytesIO(content.encode("utf-8"))
        mimetype = "text/plain"
        download_name = filename + ".txt"

    elif file_format == "docx":
        doc = Document()
        for line in content.splitlines():
            doc.add_paragraph(line)
        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        mimetype = (
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        )
        download_name = filename + ".docx"

    elif file_format == "pdf":
        buffer = io.BytesIO()
        pdf = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=18 * mm,
            leftMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=18 * mm
        )
        styles = getSampleStyleSheet()
        story = []
        for line in content.splitlines():
            safe_line = (
                line.replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )
            story.append(Paragraph(safe_line or " ", styles["Normal"]))
            story.append(Spacer(1, 4))
        pdf.build(story)
        buffer.seek(0)
        mimetype = "application/pdf"
        download_name = filename + ".pdf"

    else:
        return jsonify({"error": "Unsupported export format."}), 400

    return send_file(
        buffer,
        as_attachment=True,
        download_name=download_name,
        mimetype=mimetype
    )


@app.route("/export/pdf", methods=["POST"])
def export_pdf():
    return export_file("pdf")


@app.route("/export/docx", methods=["POST"])
def export_docx():
    return export_file("docx")


@app.route("/robots.txt")
def robots():
    return "User-agent: *\nAllow: /\n", 200, {
        "Content-Type": "text/plain"
    }


@app.route("/sitemap.xml")
def sitemap():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://florence-ai-1.onrender.com/</loc>
  </url>
</urlset>"""
    return xml, 200, {"Content-Type": "application/xml"}


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", 5000)),
        debug=False
    )

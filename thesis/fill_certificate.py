import fitz

src = "/Users/sinhmar/thelastride/thesis/similarity_certificate.pdf"
dst = "/Users/sinhmar/thelastride/thesis/similarity_certificate_filled.pdf"

title = ("An Adaptive Deep Reinforcement Learning Framework for Cooperative "
         "Packet Forwarding in Selfish Internet-of-Vehicles Networks")
name       = "Nishant Kaliyar"
roll       = "24MCS001"
supervisor = "Dr. Naveen Chauhan, Associate Professor, Dept. of CSE, NIT Hamirpur"
department = "Computer Science and Engineering"
date_str   = "29/05/2026"
software   = "Turnitin"
sub_id     = "trn:oid:::27992:140908338"
similarity = "9%"
total_pages = "76"
word_count  = "19614"

doc = fitz.open(src)
page = doc[0]
white = (1, 1, 1)
black = (0, 0, 0)
fs = 9.5  # font size for filled values

def cover_and_write(page, rect, text, fontsize=fs):
    page.draw_rect(rect, color=white, fill=white)
    page.insert_text((rect.x0 + 1, rect.y1 - 1.5), text,
                     fontsize=fontsize, color=black)

# ── Top label rows (after colon at x=195) ──────────────────────────────────
# Title (long — split into two lines)
cover_and_write(page, fitz.Rect(195, 208, 530, 222), title[:72], fontsize=8.5)
cover_and_write(page, fitz.Rect(195, 218, 530, 231), title[72:], fontsize=8.5)

cover_and_write(page, fitz.Rect(195, 228, 420, 242), name)
cover_and_write(page, fitz.Rect(195, 249, 420, 263), supervisor)
cover_and_write(page, fitz.Rect(195, 268, 420, 282), department)

# ── Declaration "I, .... Roll No. .... certify" line (y≈302) ──────────────
# Cover full dotted first line and rewrite with name + roll
cover_and_write(page, fitz.Rect(88, 292, 526, 308),
                f"I,  {name}   Roll No. {roll}   certify  that  I  have")

# ── Roll No of student line (y≈384) ───────────────────────────────────────
cover_and_write(page, fitz.Rect(220, 375, 400, 390), roll)

# ── I/We supervisor line (y≈403) ──────────────────────────────────────────
cover_and_write(page, fitz.Rect(104, 394, 526, 409),
                "Dr. Naveen Chauhan, Associate Professor, Dept. of CSE, NIT Hamirpur")

# ── Uploaded on date (end of line y≈473) ──────────────────────────────────
cover_and_write(page, fitz.Rect(448, 464, 526, 479), date_str)

# ── Software / Date / Submission ID (y≈511) ────────────────────────────────
cover_and_write(page, fitz.Rect(176, 501, 258, 517), software)
cover_and_write(page, fitz.Rect(286, 501, 358, 517), date_str)
cover_and_write(page, fitz.Rect(420, 501, 526, 517), sub_id, fontsize=7.5)

# ── Similarity / Total Pages / Total Word Count (y≈530) ───────────────────
cover_and_write(page, fitz.Rect(210, 520, 270, 536), similarity)
cover_and_write(page, fitz.Rect(340, 520, 400, 536), total_pages)
cover_and_write(page, fitz.Rect(460, 520, 526, 536), word_count)

# ── Date before supervisor signature (y≈575) ──────────────────────────────
cover_and_write(page, fitz.Rect(72, 568, 180, 583), date_str)

doc.save(dst)
print("Done —", dst)

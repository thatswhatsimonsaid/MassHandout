# Mass Booklet Generator 📖✨

Welcome! This friendly tool helps you quickly and easily create beautiful, ready-to-print Catholic Mass booklets in both English and Vietnamese. Say goodbye to manual copy-pasting and formatting headaches!

---

## Contributors

- **Project Lead (and Ủy Viên `Ban Phụng Vụ`):** `Tr. Simon Nguyen`
- **Software Development (Technical):** `Tr. Andrew Tran` (**`Tech-Lead`**)
- **Consultants:**
  - **Ủy Viên `Ban Ơn Gọi`:** `Tr. Dan Dinh`
  - (And) All members of `Ban Chấp Hành Trung Ương (BCHTU) Ban Phụng Vụ`

---

## `High-Level` System Design Diagram

![Mass-Handout-High-Level-System-Design-Diagram](./images/mass_handout_high_level_system_design_diagram.png)

- Integrates with the following (`"systems"` (i.e. `repositories`)):
  - Input:
    - `Catholic-Readings-English-API` (`CREA`): https://github.com/AndrewTran03/catholic-readings-english-api
    - `Catholic-Readings-Vietnamese-API` (`CRVA`): https://github.com/AndrewTran03/catholic-readings-vietnamese-api
  - Output:
    - `VEYM-BHT`: https://github.com/veym-timothy/veym-bht

---

## What It Does 🌟

* **Automatic Scripture Fetching:** Pulls the official daily scripture readings and liturgical celebrations automatically via the [Catholic-Readings-English-API](https://github.com/AndrewTran03/catholic-readings-english-api) (CREA), [Catholic-Readings-Vietnamese-API](https://github.com/AndrewTran03/catholic-readings-vietnamese-api) (CRVA), and the Liturgical Calendar API for any date you choose.
* **Custom Hymns & Details:** Seamlessly integrates your opening hymns, offertory songs, communion music, and church/organization name.
* **Instant Word Documents:** Generates a polished, professionally formatted Microsoft Word document (`.docx`) saved right to your folder, ready for printing or final edits.

---

## ⚠️ Important Note on Quality

Technology is never perfect. Upstream API data or automated formatting can still miss edge-case layout nuances. **Please carefully review, proofread, and reformat every generated booklet as needed before printing or using it for Mass.**

---

## Folder Guide 🗂️

* **`src/config/`**: Where your settings live. You can set up single dates or batch lists of dates and customize your hymns.
* **`output/`**: Where your freshly generated Mass booklets appear like magic!
* **`experiments/`**: Advanced cluster folder. (Note: Most users should stick to single runs; this was primarily built for bulk QA testing across a wide range of dates.)
* **`scripts/`**: Convenience shell scripts (`single_run.sh`, `experiment_run.sh`) for running single or batch booklet generation.
* **`src/`**: The behind-the-scenes engine that does all the heavy lifting.

---

## How to Use It 🚀

### 0. Customize Your Settings (Before You Run!)
Before running either script, make sure to update your settings inside the **`src/config/`** folder to match your event and preferences:
* **`date`**: Enter your target Mass date in `MMDDYY` format.
* **`organization`**: Type the name of your church, community, or group.
* **`event_name`**: Specify the name of the special Mass or event (e.g., Sunday Mass, Feast Day).
* **`hymns`**: Customize your titles, choruses, and verses for the opening, offertory, communion, and closing/recessional songs.
* **`reading1`, `psalm`, `reading2`, `alleluia`, `gospel`**: Set your preferred languages (`"eng"` for CREA English readings or `"viet"` for CRVA Vietnamese readings) and choose your option index if there are multiple choices.

### 1. Create a Single Booklet (Recommended!)

For everyday use, simply run a single generation:

```bash
./scripts/single_run.sh
```

Or launch the Streamlit web interface with:

```bash
make run
```

Your finished document will pop right into the **`output/`** folder!

### 2. Batch Mode (Advanced HPC Users)

If you have access to a High-Performance Computing (HPC) cluster, you can run bulk document generations across multiple dates using:

```bash
./scripts/experiment_run.sh
```

However, this configuration is provided primarily as an option for quality assurance. The experimental run was built by the developers to perform quality assurance checks across many dates, and the main recommendation for everyday use is to stick with the single run script. 

---

## Thank You 🙏

Thank you for using this tool, and **THANK YOU** for taking the care to ensuring a beautiful and sacred Mass. It is my hope that this tool will allow others to [actively participate](https://www.vatican.va/archive/hist_councils/ii_vatican_council/documents/vat-ii_const_19631204_sacrosanctum-concilium_en.html#:~:text=II.%20The%20Promotion%20of%20Liturgical%20Instruction%20and%20Active%20Participation) at Mass. Please do not hesitate to email me with questions or comments! I would LOVE to hear how you are using this tool, and listen to your insights.

<div style="font-family: sans-serif; line-height: 1; font-size: 13px; color: #555;">
  <p style="margin: 0; font-style: italic;">Leave the Mass, live the Mass!</p>
  <p style="margin: 0; font-size: 14px; color: #111;"><b>Tr. John Paul II Nguyễn Dovan Simon</b></p>
  <p style="margin: 0;"><a href="mailto:simon.nguyen1@veym.net" style="color: #0056b3; text-decoration: underline;">simon.nguyen1@veym.net</a></p>
  <p style="margin: 0; font-size: 11px; color: #777;">This website is a personal project and not endorsed by VEYM.</p>
</div>

<!-- <p style="margin: 2px 0 2px 0; font-family: sans-serif; font-size: 13px; color: #444;">Ủy Viên Phụng Vụ Ban Chấp Hành Trung Ương 2026-2030</p> -->

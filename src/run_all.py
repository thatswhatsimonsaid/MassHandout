import os
from datetime import datetime

from src.build_booklet.builder import build_booklet_template_data, create_booklet_docx
from src.config.experiment_config import EXPERIMENT_CONFIG
from src.liturgy_of_the_eucharist.liturgy_of_the_eucharist_service import (
    generate_liturgy_of_the_eucharist_section_content,
)
from src.liturgy_of_the_word.liturgy_of_the_word_service import generate_liturgy_of_the_word_section_content


def run_all_local():
    """Generate Mass booklets sequentially for every date in EXPERIMENT_CONFIG."""
    output_dir = str(EXPERIMENT_CONFIG["output_dir"])
    os.makedirs(output_dir, exist_ok=True)

    eucharist_content = generate_liturgy_of_the_eucharist_section_content()

    for date_str in EXPERIMENT_CONFIG["dates"]:
        print(f"Generating booklet for date: {date_str}...")
        user_inputs = dict(EXPERIMENT_CONFIG["default_inputs"])
        user_inputs["date"] = date_str
        target_date = datetime.strptime(date_str, "%m%d%y").date()

        liturgy_content = generate_liturgy_of_the_word_section_content(
            day=target_date.day,
            month=target_date.month,
            year=target_date.year,
        )
        final_data = build_booklet_template_data(user_inputs, liturgy_content, eucharist_content=eucharist_content)

        filename = os.path.join(output_dir, f"Mass_Booklet_{date_str}.docx")
        create_booklet_docx(user_inputs, final_data, filename=filename)
        print(f"Saved: {filename}")


if __name__ == "__main__":
    run_all_local()

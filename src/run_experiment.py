import os

from src.config.experiment_config import EXPERIMENT_CONFIG as CONFIG


def generate_sbatch():
    job_dir = "experiments/job_scripts"
    log_out_dir = "experiments/slurm_logs/out"
    log_err_dir = "experiments/slurm_logs/err"

    os.makedirs(job_dir, exist_ok=True)
    os.makedirs(log_out_dir, exist_ok=True)
    os.makedirs(log_err_dir, exist_ok=True)

    dates_str = " ".join(CONFIG["dates"])
    scfg = CONFIG["slurm"]

    sbatch_content = f"""#!/bin/bash
#SBATCH --job-name=mass_booklets
#SBATCH --output={log_out_dir}/mass_%A_%a.out
#SBATCH --error={log_err_dir}/mass_%A_%a.err
#SBATCH --array=0-{len(CONFIG["dates"]) - 1}
#SBATCH --partition={scfg["partition"]}
#SBATCH --time={scfg["time"]}
#SBATCH --mem-per-cpu={scfg["mem_per_cpu"]}
#SBATCH --mail-type={scfg["mail_type"]}
#SBATCH --mail-user={scfg["mail_user"]}

source /mnt/beegfs/homes/simondn/MassHandout/.venv/bin/activate
export PYTHONPATH=.

DATES=({dates_str})
TARGET_DATE=${{DATES[$SLURM_ARRAY_TASK_ID]}}

python -c "
import os
from datetime import datetime
from src.build_booklet.builder import build_booklet_template_data, create_booklet_docx
from src.config.experiment_config import EXPERIMENT_CONFIG as CONFIG
from src.liturgy_of_the_word.liturgy_of_the_word_service import generate_liturgy_of_the_word_section_content

date_str = '$TARGET_DATE'
os.makedirs(CONFIG['output_dir'], exist_ok=True)
user_inputs = CONFIG['default_inputs'].copy()
user_inputs['date'] = date_str
target_date = datetime.strptime(date_str, '%m%d%y').date()

liturgy_content = generate_liturgy_of_the_word_section_content(
    day=target_date.day,
    month=target_date.month,
    year=target_date.year,
)
final_data = build_booklet_template_data(user_inputs, liturgy_content)
filename = os.path.join(CONFIG['output_dir'], f'Mass_Booklet_{{date_str}}.docx')
create_booklet_docx(user_inputs, final_data, filename=filename)
"
"""
    sbatch_path = os.path.join(job_dir, "run_mass_array.sbatch")
    with open(sbatch_path, "w") as f:
        f.write(sbatch_content)
    print(f"Generated {sbatch_path} successfully!")


if __name__ == "__main__":
    generate_sbatch()

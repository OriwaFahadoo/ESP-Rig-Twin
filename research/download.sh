#!/usr/bin/env bash
# Saves openly available papers and datasheets to your computer.
# Files go to ignored folders, so they are never pushed to GitHub.
cd "$(dirname "$0")/.." || exit 1
mkdir -p research/papers/local equipment/datasheets

get() {   # get <file> <url>
  if [ -s "$1" ]; then echo "have    $1"; return; fi
  if curl -fsSL --max-time 120 -o "$1.part" "$2" && [ "$(head -c 4 "$1.part")" = "%PDF" ]; then
    mv "$1.part" "$1"; echo "saved   $1"
  else
    rm -f "$1.part"; echo "FAILED  $1  -> open in a browser: $2"
  fi
}

P=research/papers/local
get $P/lingom_esp_system_model.pdf        https://www.osti.gov/servlets/purl/1847523
get $P/esn_esp_well_model.pdf             https://arxiv.org/pdf/2409.19140
get $P/sensorless_esp_motor_control.pdf   https://arxiv.org/pdf/2503.22855
get $P/vivek2002_simulink_pump.pdf        https://www.iitk.ac.in/npsc/Papers/NPSC2002/131.pdf
get $P/amao_esp_course_slides.pdf         https://faculty.ksu.edu.sa/sites/default/files/4-electricalsubmersiblepumps.pdf
get $P/lea_esp_run_life.pdf               https://www.swpshortcourse.org/sites/default/files/papers/27.pdf
get $P/alballam2022_kuwait_reliability.pdf https://www.lidsen.com/journals/jept/jept-04-04-036/jept.2204036.pdf
get $P/fakher2021_failure_review.pdf      https://link.springer.com/content/pdf/10.1007/s13202-021-01271-6.pdf

D=equipment/datasheets
get $D/slb_reda_maximus_motor.pdf         https://www.slb.com/-/media/files/al/product-sheet/reda-maximus-bolt-on-motors-ps.ashx
get $D/slb_phoenix_xt150_gauge.pdf        https://www.slb.com/-/media/files/al/product-sheet/phoenix-xt150-ps.ashx
get $D/slb_esp_brochure.pdf               https://www.slb.com/-/media/files/al/brochure/electric-submersible-pumps-br.ashx
get $D/kerite_esp_cable.pdf               https://marmoniei.com/wp-content/uploads/2025/02/Kerite-Pump-Cable-Brochure-12.23.pdf
get $D/bakerhughes_electrospeed_drive.pdf https://dam.bakerhughes.com/m/421023c7706907a0/original/electrospeed-advantage-indoor-vsd-slsh.pdf
get $D/speedstar_mvd_drive.pdf            https://www.sensiaglobal.com/getmedia/b2625578-10eb-460b-9e7f-6651ce825c4c/Speedstar-MVD-Nema-3-15-AL-43886-PS.pdf
get $D/alkhorayef_spectrum_gauge.pdf      https://alkhorayefpetroleum.com/wp-content/uploads/2025/03/SPECTRUM-Downhole-Monitoring-System.pdf

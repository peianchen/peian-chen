# Website content references

Reviewed on 2026-10-20. The Chinese and English pages paraphrase the owner's public
GitHub profile, project documentation, and professional sections of the owner's
104 resume. Reading these sources is not a fresh build, training run, hardware
measurement, or independent validation of results.

| Reference | Website use |
| --- | --- |
| [Profile, Chinese](https://github.com/peianchen/peianchen/blob/685b14f203ccd78232838a1cdbf8b5fe01b25a0f/README.zh-TW.md), [English](https://github.com/peianchen/peianchen/blob/685b14f203ccd78232838a1cdbf8b5fe01b25a0f/README.md) | Doctoral-student wording, research fields, education, current focus, KiCad, firmware, mobile/data workflows, and scientific tools. |
| [ThermoPatch](https://github.com/peianchen/ThermoPatch/blob/0caec5721bbd77950328a94328667d66710b50b7/README.md) | Six-location visualization, BLE device state, battery/charging, Firebase and explicit Nordic DFU target selection. History and compatibility checks remain limited. |
| [SpaceCellCam](https://github.com/peianchen/SpaceCellCam/blob/198a8e379774dd3d599571aff9dcee8669607188/README.md) | Configured 10-second QSXGA capture, focus reuse, PSRAM copy, standby, and microSD write checks. Capture firmware is not described as an included image-analysis package. |
| [Space BMC Core](https://github.com/peianchen/Space-BMC-Core-SEMC/blob/320f48addf2a194d3477b84d854233d31dcd07d0/README.md) | Timeout latching, clearing, restart and cycle-accurate simulation. Explicitly excludes recovery sequencing and the Recovery FSM. |
| ThermoPatch-nRF54L15 (December 2026 update) | R2 device-side temperature logging and BLE history, separate sensor diagnostics, R35 CAD views and simulated lid deflection. |
| [Galaxy Watch Sensor Monitor](https://github.com/peianchen/GalaxyWatchSensorMonitor/blob/6a75d5f7530ad5542a75d5810626d59615f9f20f/README.md) | On-demand skin/ambient temperature, one-callback tracker lifecycle, disabled PPG extension and SDK/device requirements. |
| [Taipei Bus Live](https://taipei-bus-live.onrender.com/) and [design notes](https://github.com/peianchen/taipei-bus-live/blob/6d9db5e534f29c82f8af1fa187779a9b900081b5/README.md) | Citywide aggregation, route matching, stop estimates and separate update times. Screenshots from the public service on 17 December 2026. |

The prior research, course, awards and journal-name records are retained. No new
publication titles, employment history, or performance claims were inferred.
On 2026-10-22, the owner authorized publication of AFPGA. A curated edition was
published with a clean root commit; the original repository and report history
remain in a separately named private backup.

## Case-study release: 2026-10-22

The three featured repositories were cloned and their README/code reviewed before
writing `content/case_studies.json`. New diagrams explain source-level workflows;
they are not photographs, screenshots, measured traces or flight evidence.

Space BMC's unchanged RTL/testbench passed 15 Questa 2025.2 checks on 2026-10-22
from an ASCII-only working path. The website links its published run record.
ThermoPatch's archived v1.0.1 test summary contains one passing test; it is not
presented as device, DFU or multi-node acceptance. No new ThermoPatch or
SpaceCellCam device experiments were performed for this content release.

## 104 professional-content review

After the initial GitHub-only revision, the owner supplied the 104 resume-list
link. The current resume was read through the existing signed-in Edge session on
2026-10-20. Only public-appropriate professional content was paraphrased:

- Independent engineering responsibility and expected doctoral completion in
  June 2027, explicitly described as expected rather than completed.
- ThermoPatch V2 local history and separated device/cloud synchronization;
  PressiBLE sensing, baseline normalization and phone-data workflow.
- ECsnap MethodSCRIPT/UART parsing, buffered storage, shared SPI and MCU migration.
- SmartStopFlow controller/app records, CAD integration and validation limits.
- Development-stage space microfluidic payload, without mission details,
  design parameters, private code or flight-qualification claims.
- Biological image/motion analysis, separately from public capture firmware.
- Completed PVA sponge-pump prototype/thesis. Undergraduate project summaries
  were excluded after the owner's follow-up; basic bachelor's education remains.
- Embedded Linux application/device integration (not kernel/driver work),
  SolidWorks and COMSOL design work.

No 104 form, resume, or visibility setting was changed. Raw resume content,
screenshots, private contact details, salary, identity numbers, residence and
job-search settings were not copied into the repository or public site. Private
research descriptions are not links to private source code or unpublished data.

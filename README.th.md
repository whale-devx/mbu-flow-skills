# MBUFlow

[English](README.md) · **ไทย** · [简体中文](README.zh-CN.md)

แบ่งฟีเจอร์หนึ่งเป็น **Unit** ที่ทีมลงมือทำแยกกันได้ ใช้ช่วง **Mob** ตกลงข้อกำหนดและตรึงสัญญาระหว่างส่วนงานก่อน จากนั้นโฮสต์จึงนำแต่ละ Unit ไปสร้างในช่วง **Bolt** สกิลช่วยวางแผน ส่วน CLI ช่วยตรวจแผนและแสดงตัวอย่าง GitHub Issues ที่จะสร้าง

![สัญญาที่ตกลงร่วมกันแยกออกเป็นสอง Unit ซึ่งนำผลกลับมาตรวจร่วมกัน](docs/assets/unit-flow.svg)

## ติดตั้งและลองกับเอเจนต์

```bash
npx skills add whale-devx/mbu-flow-skills --skill mbu-flow
```

หากใช้ checkout ในเครื่อง ให้รัน `npx skills add . --skill mbu-flow` จากรากรีโป ไฟล์สกิลทั้งหมดอยู่ใน `skills/mbu-flow/` ลองสั่งว่า “อ่าน PRD และแบบที่มีอยู่ ตรึงสัญญาของฟีเจอร์นี้ แบ่งเป็น Unit อิสระ แล้วแสดงตัวอย่าง issue โดยใช้ policy ปัจจุบัน”

## ตรวจแผนตัวอย่างแบบออฟไลน์

ใช้ Python 3.11 ขึ้นไป ตัวอย่างนี้เป็นแผนสำหรับทดสอบ คำสั่ง `tickets` แบบไม่มีแฟล็กแสดงร่างในเครื่อง

```bash
python -m venv .venv
# macOS/Linux; on Windows use .venv\Scripts\activate
source .venv/bin/activate
python -m pip install -r skills/mbu-flow/scripts/requirements.txt
python skills/mbu-flow/scripts/mbu.py validate --root examples/independent-units
python skills/mbu-flow/scripts/mbu.py tickets --root examples/independent-units
python -m unittest discover -s tests -v
```

สร้างเอกสารร่างในโปรเจกต์เป้าหมายได้ด้วยคำสั่งนี้ เลือกโปรไฟล์ `minimal`, `backend`, `frontend` หรือ `full` ได้ เมื่อเรียกจากรีโปอื่นให้ใช้เส้นทางจริงของสกิลที่ติดตั้ง

```bash
python skills/mbu-flow/scripts/mbu.py init --root /path/to/project --profile backend --repository owner/repo
```

## ตรวจไฟล์ที่ Unit แก้

ระบุ commit ฐานของงานและ commit ปลายทาง โดยใช้แผนและ policy ที่ตรวจแล้วจากราก Git

```bash
python skills/mbu-flow/scripts/mbu.py check-changes --root . --unit U001 --base <base-sha> --head HEAD
```

รหัสจบ `0` หมายถึงไฟล์ที่แก้อยู่ในขอบเขต, `1` หมายถึงพบไฟล์นอกขอบเขต และ `2` หมายถึงแผน รหัส Unit หรือช่วง Git ใช้ไม่ได้ ต้องทดสอบโค้ดจริงเพิ่มเพื่อยืนยันว่าแต่ละ Unit ทำงานได้อิสระ [คู่มือตรวจสอบ](skills/mbu-flow/references/VERIFICATION.md)

## สร้าง GitHub Issues

ให้เจ้าของตรวจแผน อนุญาตรีโปเป้าหมายใน `.mbu-flow/policy.yaml` แล้วใช้บัญชี GitHub CLI ที่ล็อกอินด้วย `--auth gh` หรือส่ง `MBUFLOW_GITHUB_TOKEN` ผ่านตัวจัดการความลับ ใช้ `tickets --root /path/to/project --check` เพื่อตรวจรายการเดิม และ `--apply` เพื่อสร้างเฉพาะรายการที่ได้รับอนุมัติ ส่วนการดูร่างแบบออฟไลน์ไม่ต้องใช้ข้อมูลรับรอง

CLI ตรวจเจ้าของไฟล์ ค่า digest ของสัญญา โควตา และรายการซ้ำ บันทึกการเขียนที่ยังยืนยันผลไม่ได้ไว้ให้ตรวจสอบ ใช้เครื่องที่รับผิดชอบการเขียนหนึ่งแห่งต่อรีโป เพื่อรักษาบันทึกให้ตรงกัน

## สิ่งที่ใช้ได้ในรุ่นนี้

รุ่น `0.1.0-alpha.1` มีเทมเพลต PRD, UX/UI, สถาปัตยกรรมและงานปฏิบัติการ รวมถึงการค้นหาความรู้แบบข้อความในเครื่อง โฮสต์รับผิดชอบการรันเอเจนต์ ทดสอบ รวมงาน และ deploy การเชื่อม Jira และ GitHub Projects ยังอยู่ในแผนพัฒนา

MBUFlow ได้แรงบันดาลใจจาก AI-DLC และกำหนดกฎความเป็นอิสระของ Unit สำหรับโครงการนี้ [PRD](docs/PRD.md) · [สถาปัตยกรรม](docs/ARCHITECTURE.md) · [แผนพัฒนา](docs/ROADMAP.md) · [ความปลอดภัย](SECURITY.md) · [การมีส่วนร่วม](CONTRIBUTING.md) · [Apache-2.0](LICENSE)

# 💿 PyUltraISO

**A lightweight, boot-preserving GUI ISO image editor for Linux.**  
**리눅스를 위한 가볍고 부팅 무결성을 보존하는 GUI ISO 이미지 편집기입니다.**

[English](#english) | [한국어](#한국어)

---

## 📸 Screenshots / 스크린샷


![PyUltraISO Main Interface](screenshots/main_ui.png)

---

<a name="english"></a>
## 🇬🇧 English

### Why PyUltraISO?
Most GUI ISO editors on Linux (such as ISO Master or AcetoneISO) strip out **El Torito boot sectors** and **Hybrid MBR/GPT partition tables** when saving modified ISO images, rendering them unbootable.  

**PyUltraISO** solves this by pairing a classic 4-pane UltraISO-style interface with Linux's standard `xorriso` backend (`-boot_image any replay`), preserving 100% of BIOS/UEFI bootability with **zero external Python (`pip`) dependencies**.

### ✨ Key Features
* **100% Boot Integrity:** Preserves BIOS & UEFI hybrid boot sectors when adding, removing, or modifying files inside Linux/Windows ISOs.
* **Classic 4-Pane UI:** Top pane for ISO structure (tree + file list) and bottom pane for local file explorer.
* **Bidirectional Drag & Drop:**
  * Drag **bottom → top** to queue files/folders into the ISO.
  * Drag **top → bottom** to extract files/folders directly to your local disk.
* **Non-Blocking Background Tasks:** Built-in multi-threading with a status-bar progress indicator prevents UI freezing on large (4GB+) ISOs.
* **Zero `pip` Dependencies:** Runs purely on Python 3 standard library (`tkinter`) and `xorriso`.
* **8 Languages Supported:** Instant UI switching between Korean, English, Chinese, Japanese, German, French, Russian, and Spanish.
* **HiDPI Friendly:** Dynamically scales `Treeview` row heights to prevent font clipping on high-resolution Linux displays.

### 📦 Installation & Usage

#### 1. Install System Dependencies
**Ubuntu / Debian (including Ubuntu 24.04 / 26.04):**
```bash
sudo apt update
sudo apt install python3 python3-tk xorriso


**Fedora:**
```bash
sudo dnf install python3 python3-tkinter xorriso
```

**Arch Linux:**
```bash
sudo pacman -S python tk xorriso
```

### 2. Clone & Run

```bash
git clone https://github.com
cd PyUltraISO
chmod +x pyultraiso.py
./pyultraiso.py
```

---

# 🇰🇷 한국어

## 개발 배경 (왜 만들었나요?)

리눅스용 기존 GUI ISO 도구(ISO Master, AcetoneISO 등)는 파일을 수정하고 저장할 때 ISO 앞부분의 부팅 섹터(El Torito)와 하이브리드 파티션 테이블(MBR/GPT)을 초기화해 버려 저장 후 부팅이 불가능해지는 치명적인 문제가 있습니다.

**PyUltraISO**는 익숙한 UltraISO 스타일의 4분할 UI 뒷단에 리눅스 표준 엔진인 `xorriso`의 부팅 복제 기능(`-boot_image any replay`)을 연동하여, 외부 파이썬(`pip`) 패키지 설치 없이도 BIOS/UEFI 부팅 기능을 100% 유지하면서 ISO를 편집·생성할 수 있도록 만든 오픈소스 도구입니다.

## ✨ 주요 기능

* **부팅 무결성 100% 보존:** 우분투·리눅스 라이브 ISO, 윈도우 설치 ISO 등의 내부 파일을 수정·추가·삭제해도 원본 부팅 구조를 그대로 유지합니다.
* **UltraISO 스타일 4분할 UI:** 상단(ISO 내부 트리/목록)과 하단(로컬 PC 탐색기 트리/목록)을 한 화면에서 직관적으로 조작합니다.
* **양방향 드래그 앤 드롭 지원:**
  * **하단 → 상단 드래그:** 로컬 파일 및 폴더를 ISO 내부로 즉시 추가 예약
  * **상단 → 하단 드래그:** ISO 내부 파일 및 폴더를 로컬 디렉토리로 즉시 추출
* **대용량 ISO 백그라운드 처리:** 멀티스레딩과 하단 상태바 진행률 표시기를 적용해 4GB 이상의 대용량 ISO 저장·추출 시에도 창이 멈추지 않습니다.
* **외부 pip 의존성 제로:** 파이썬 기본 내장 `tkinter`와 `xorriso`만으로 실행됩니다.
* **8개 국어 실시간 전환:** 한국어, 영어, 중국어, 일본어, 독일어, 프랑스어, 러시아어, 스페인어 UI를 재시작 없이 즉시 변경할 수 있습니다.
* **고해상도(HiDPI) 글자 잘림 방지:** 시스템 폰트 높이를 자동 계산해 행 간격을 최적화합니다.

## 📦 설치 및 실행 방법

### 1. 시스템 필수 패키지 설치

**우분투 / 데비안 계열 (Ubuntu 24.04 / 26.04 포함):**
```bash
sudo apt update
sudo apt install python3 python3-tk xorriso
```

**페도라 (Fedora):**
```bash
sudo dnf install python3 python3-tkinter xorriso
```

**아치 리눅스 (Arch Linux):**
```bash
sudo pacman -S python tk xorriso
```

### 2. 저장소 복제 및 실행

```bash
git clone https://github.com/QMDEV000/PyUltraISO.git
cd PyUltraISO
chmod +x pyultraiso.py
./pyultraiso.py
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

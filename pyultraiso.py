#!/usr/bin/env python3
"""
PyUltraISO - A lightweight, boot-preserving GUI ISO editor for Linux
Features: Background Threading & Progressbar, Bidirectional Drag & Drop,
          8 Languages, HiDPI Font Fix, Zero-pip Dependencies
Dependencies: Python 3 (tkinter), xorriso
License: MIT
"""

import os
import re
import shutil
import subprocess
import tempfile
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, font as tkfont


# 8개 국어 다국어 사전 (한국어, 영어, 중국어, 일본어, 독일어, 프랑스어, 러시아어, 스페인어)
TRANSLATIONS = {
    "ko": {
        "lang_name": "한국어 (Korean)",
        "menu_file": "파일(F)",
        "new_iso": "새 ISO 이미지 (New)",
        "open_iso": "열기 (Open)...",
        "save_iso": "저장 (Save)",
        "save_as": "다른 이름으로 저장 (Save As)...",
        "exit": "종료 (Exit)",
        "menu_action": "작업(A)",
        "add_files": "파일 추가 (Add Files)...",
        "add_folder": "폴더 추가 (Add Folder)...",
        "new_folder": "새 폴더 만들기 (New Folder)",
        "delete_item": "선택 항목 삭제 (Delete)",
        "extract_item": "로컬 폴더로 추출 (Extract)...",
        "menu_boot": "부팅(B)",
        "load_boot": "부트 파일 불러오기 (Load Boot File)...",
        "save_boot": "부트 파일 추출 (Save Boot File)...",
        "menu_lang": "언어(L) / Language",
        "tb_new": "새로 만들기",
        "tb_open": "열기",
        "tb_save": "저장",
        "tb_add_local": "ISO로 추가",
        "tb_extract": "로컬로 추출",
        "tb_mkdir": "ISO 새 폴더",
        "tb_del": "ISO 항목 삭제",
        "badge_new": "상태: 새 이미지",
        "badge_boot": "부팅 가능 (Bootable ISO)",
        "badge_noboot": "비부팅 (Non-Bootable)",
        "pane_iso": "ISO 이미지 내용 (상단) - 드래그하여 하단으로 추출 가능",
        "pane_local": "로컬 컴퓨터 탐색기 (하단) - 드래그하여 상단으로 추가 가능",
        "btn_up": "상위 폴더",
        "col_name": "이름",
        "col_size": "크기 (Bytes)",
        "col_type": "유형",
        "col_status": "상태",
        "type_dir": "폴더",
        "type_file": "파일",
        "status_orig": "원본",
        "status_added": "추가됨(+)",
        "status_newdir": "새 폴더(+)",
        "ready": "준비 완료 (상·하단 드래그 앤 드롭 지원)",
        "msg_new": "새 빈 ISO 프로젝트가 생성되었습니다.",
        "msg_analyzing": "ISO 구조 분석 중...",
        "msg_opened": "열기 완료",
        "msg_building": "부팅 무결성 유지하며 대용량 ISO 빌드 중... 잠시만 기다려주세요.",
        "msg_saved": "ISO 저장이 완료되었습니다.",
        "msg_extracting": "선택한 항목을 로컬로 추출 중...",
        "msg_extracted": "추출 완료",
        "msg_busy": "현재 백그라운드 작업이 진행 중입니다. 완료 후 시도해주세요.",
        "msg_pending_extract": "아직 ISO에 저장되지 않은 신규 추가 항목은 추출할 수 없습니다.",
        "msg_select_local": "하단 로컬 탐색기에서 추가할 파일이나 폴더를 선택하세요.",
        "dlg_mkdir_title": "새 폴더",
        "dlg_mkdir_prompt": "생성할 폴더 이름을 입력하세요:",
        "dnd_to_iso": "+ ISO로 추가",
        "dnd_to_local": "↓ 로컬로 추출",
        "err_dep": "시스템에 'xorriso'가 설치되어 있지 않습니다.\n'sudo apt install xorriso' 실행 후 다시 시작하세요.",
    },
    "en": {
        "lang_name": "English",
        "menu_file": "File(F)",
        "new_iso": "New ISO Image",
        "open_iso": "Open...",
        "save_iso": "Save",
        "save_as": "Save As...",
        "exit": "Exit",
        "menu_action": "Actions(A)",
        "add_files": "Add Files...",
        "add_folder": "Add Folder...",
        "new_folder": "New Folder",
        "delete_item": "Delete Selected",
        "extract_item": "Extract to Local...",
        "menu_boot": "Bootable(B)",
        "load_boot": "Load Boot File...",
        "save_boot": "Save Boot File...",
        "menu_lang": "Language(L)",
        "tb_new": "New",
        "tb_open": "Open",
        "tb_save": "Save",
        "tb_add_local": "Add to ISO",
        "tb_extract": "Extract",
        "tb_mkdir": "New ISO Folder",
        "tb_del": "Delete ISO Item",
        "badge_new": "Status: New Image",
        "badge_boot": "Bootable ISO",
        "badge_noboot": "Non-Bootable ISO",
        "pane_iso": "ISO Image Content (Top) - Drag down to extract",
        "pane_local": "Local File Explorer (Bottom) - Drag up to add",
        "btn_up": "Up",
        "col_name": "Name",
        "col_size": "Size (Bytes)",
        "col_type": "Type",
        "col_status": "Status",
        "type_dir": "Folder",
        "type_file": "File",
        "status_orig": "Original",
        "status_added": "Added(+)",
        "status_newdir": "New Dir(+)",
        "ready": "Ready (Bidirectional Drag & Drop supported)",
        "msg_new": "New empty ISO project created.",
        "msg_analyzing": "Analyzing ISO structure...",
        "msg_opened": "Opened",
        "msg_building": "Building bootable ISO in background... Please wait.",
        "msg_saved": "ISO saved successfully.",
        "msg_extracting": "Extracting items to local directory...",
        "msg_extracted": "Extracted to",
        "msg_busy": "A background task is currently running. Please wait.",
        "msg_pending_extract": "Cannot extract unsaved pending items. Save the ISO first.",
        "msg_select_local": "Select files or folders in the local pane below first.",
        "dlg_mkdir_title": "New Folder",
        "dlg_mkdir_prompt": "Enter new folder name:",
        "dnd_to_iso": "+ Add to ISO",
        "dnd_to_local": "↓ Extract to Local",
        "err_dep": "'xorriso' is not installed.\nRun 'sudo apt install xorriso' and restart.",
    },
    "zh": {
        "lang_name": "中文 (Chinese)",
        "menu_file": "文件(F)",
        "new_iso": "新建 ISO 镜像",
        "open_iso": "打开...",
        "save_iso": "保存",
        "save_as": "另存为...",
        "exit": "退出",
        "menu_action": "操作(A)",
        "add_files": "添加文件...",
        "add_folder": "添加文件夹...",
        "new_folder": "新建文件夹",
        "delete_item": "删除所选",
        "extract_item": "提取到本地...",
        "menu_boot": "启动(B)",
        "load_boot": "加载引导文件...",
        "save_boot": "提取引导文件...",
        "menu_lang": "语言(L) / Language",
        "tb_new": "新建",
        "tb_open": "打开",
        "tb_save": "保存",
        "tb_add_local": "添加到 ISO",
        "tb_extract": "提取到本地",
        "tb_mkdir": "新建 ISO 文件夹",
        "tb_del": "删除 ISO 项目",
        "badge_new": "状态: 新镜像",
        "badge_boot": "可引导 ISO (Bootable)",
        "badge_noboot": "不可引导 (Non-Bootable)",
        "pane_iso": "ISO 镜像内容 (上方) - 向下拖拽可提取",
        "pane_local": "本地文件浏览器 (下方) - 向上拖拽可添加",
        "btn_up": "上一级",
        "col_name": "名称",
        "col_size": "大小 (Bytes)",
        "col_type": "类型",
        "col_status": "状态",
        "type_dir": "文件夹",
        "type_file": "文件",
        "status_orig": "原始",
        "status_added": "已添加(+)",
        "status_newdir": "新文件夹(+)",
        "ready": "就绪 (支持上下双向拖拽)",
        "msg_new": "已创建新的空 ISO 项目。",
        "msg_analyzing": "正在后台分析 ISO...",
        "msg_opened": "已打开",
        "msg_building": "正在后台构建可引导 ISO，请稍候...",
        "msg_saved": "ISO 保存成功。",
        "msg_extracting": "正在后台提取文件...",
        "msg_extracted": "已提取至",
        "msg_busy": "后台任务正在运行中，请稍候再试。",
        "msg_pending_extract": "无法提取尚未保存的新增项目，请先保存 ISO。",
        "msg_select_local": "请先在下方本地浏览器中选择文件或文件夹。",
        "dlg_mkdir_title": "新建文件夹",
        "dlg_mkdir_prompt": "请输入新文件夹名称：",
        "dnd_to_iso": "+ 添加到 ISO",
        "dnd_to_local": "↓ 提取到本地",
        "err_dep": "系统未安装 'xorriso'。\n请运行 'sudo apt install xorriso' 后重试。",
    },
    "ja": {
        "lang_name": "日本語 (Japanese)",
        "menu_file": "ファイル(F)",
        "new_iso": "新規 ISO イメージ",
        "open_iso": "開く...",
        "save_iso": "保存",
        "save_as": "名前を付けて保存...",
        "exit": "終了",
        "menu_action": "操作(A)",
        "add_files": "ファイルの追加...",
        "add_folder": "フォルダの追加...",
        "new_folder": "新規フォルダ作成",
        "delete_item": "選択項目を削除",
        "extract_item": "ローカルへ抽出...",
        "menu_boot": "ブート(B)",
        "load_boot": "ブートファイルの読込...",
        "save_boot": "ブートファイルの抽出...",
        "menu_lang": "言語(L) / Language",
        "tb_new": "新規",
        "tb_open": "開く",
        "tb_save": "保存",
        "tb_add_local": "ISO に追加",
        "tb_extract": "ローカルへ抽出",
        "tb_mkdir": "ISO 新規フォルダ",
        "tb_del": "ISO 項目削除",
        "badge_new": "状態: 新規イメージ",
        "badge_boot": "ブート可能 (Bootable)",
        "badge_noboot": "ブート不可 (Non-Bootable)",
        "pane_iso": "ISO イメージ内容 (上部) - 下へドラッグで抽出",
        "pane_local": "ローカルエクスプローラー (下部) - 上へドラッグで追加",
        "btn_up": "上へ",
        "col_name": "名前",
        "col_size": "サイズ (Bytes)",
        "col_type": "種類",
        "col_status": "状態",
        "type_dir": "フォルダ",
        "type_file": "ファイル",
        "status_orig": "既存",
        "status_added": "追加(+)",
        "status_newdir": "新規(+)",
        "ready": "準備完了 (上下ドラッグ＆ドロップ対応)",
        "msg_new": "新しい空の ISO プロジェクトを作成しました。",
        "msg_analyzing": "バックグラウンドで ISO を解析中...",
        "msg_opened": "読み込み完了",
        "msg_building": "ブート情報を保持して ISO をビルド中... お待ちください。",
        "msg_saved": "ISO の保存が完了しました。",
        "msg_extracting": "ファイルをバックグラウンドで抽出中...",
        "msg_extracted": "抽出完了",
        "msg_busy": "現在バックグラウンド処理が実行中です。完了までお待ちください。",
        "msg_pending_extract": "未保存の追加項目は抽出できません。先に保存してください。",
        "msg_select_local": "下部のローカル画面から追加する項目を選択してください。",
        "dlg_mkdir_title": "新規フォルダ",
        "dlg_mkdir_prompt": "フォルダ名を入力してください：",
        "dnd_to_iso": "+ ISO に追加",
        "dnd_to_local": "↓ ローカルへ抽出",
        "err_dep": "'xorriso' がインストールされていません。\n'sudo apt install xorriso' を実行してください。",
    },
    "de": {
        "lang_name": "Deutsch (German)",
        "menu_file": "Datei(F)",
        "new_iso": "Neues ISO-Abbild",
        "open_iso": "Öffnen...",
        "save_iso": "Speichern",
        "save_as": "Speichern unter...",
        "exit": "Beenden",
        "menu_action": "Aktionen(A)",
        "add_files": "Dateien hinzufügen...",
        "add_folder": "Ordner hinzufügen...",
        "new_folder": "Neuer Ordner",
        "delete_item": "Auswahl löschen",
        "extract_item": "Lokal entpacken...",
        "menu_boot": "Bootfähig(B)",
        "load_boot": "Boot-Datei laden...",
        "save_boot": "Boot-Datei extrahieren...",
        "menu_lang": "Sprache(L) / Language",
        "tb_new": "Neu",
        "tb_open": "Öffnen",
        "tb_save": "Speichern",
        "tb_add_local": "Zu ISO hinzufügen",
        "tb_extract": "Entpacken",
        "tb_mkdir": "Neuer ISO-Ordner",
        "tb_del": "ISO-Element löschen",
        "badge_new": "Status: Neues Abbild",
        "badge_boot": "Bootfähiges ISO",
        "badge_noboot": "Nicht bootfähig",
        "pane_iso": "ISO-Abbildinhalt (Oben) - Nach unten ziehen zum Entpacken",
        "pane_local": "Lokaler Dateimanager (Unten) - Nach oben ziehen zum Hinzufügen",
        "btn_up": "Hoch",
        "col_name": "Name",
        "col_size": "Größe (Bytes)",
        "col_type": "Typ",
        "col_status": "Status",
        "type_dir": "Ordner",
        "type_file": "Datei",
        "status_orig": "Original",
        "status_added": "Hinzugefügt(+)",
        "status_newdir": "Neu(+)",
        "ready": "Bereit (Drag & Drop unterstützt)",
        "msg_new": "Neues leeres ISO-Projekt erstellt.",
        "msg_analyzing": "Analysiere ISO im Hintergrund...",
        "msg_opened": "Geöffnet",
        "msg_building": "Erstelle bootfähiges ISO... Bitte warten.",
        "msg_saved": "ISO erfolgreich gespeichert.",
        "msg_extracting": "Entpacke Dateien im Hintergrund...",
        "msg_extracted": "Entpackt nach",
        "msg_busy": "Ein Hintergrundprozess läuft bereits. Bitte warten.",
        "msg_pending_extract": "Nicht gespeicherte Elemente können nicht entpackt werden.",
        "msg_select_local": "Bitte wählen Sie unten lokale Dateien oder Ordner aus.",
        "dlg_mkdir_title": "Neuer Ordner",
        "dlg_mkdir_prompt": "Neuen Ordnernamen eingeben:",
        "dnd_to_iso": "+ Zu ISO hinzufügen",
        "dnd_to_local": "↓ Lokal entpacken",
        "err_dep": "'xorriso' ist nicht installiert.\nBitte 'sudo apt install xorriso' ausführen.",
    },
    "fr": {
        "lang_name": "Français (French)",
        "menu_file": "Fichier(F)",
        "new_iso": "Nouvelle image ISO",
        "open_iso": "Ouvrir...",
        "save_iso": "Enregistrer",
        "save_as": "Enregistrer sous...",
        "exit": "Quitter",
        "menu_action": "Actions(A)",
        "add_files": "Ajouter des fichiers...",
        "add_folder": "Ajouter un dossier...",
        "new_folder": "Nouveau dossier",
        "delete_item": "Supprimer la sélection",
        "extract_item": "Extraire en local...",
        "menu_boot": "Démarrage(B)",
        "load_boot": "Charger fichier boot...",
        "save_boot": "Extraire fichier boot...",
        "menu_lang": "Langue(L) / Language",
        "tb_new": "Nouveau",
        "tb_open": "Ouvrir",
        "tb_save": "Enregistrer",
        "tb_add_local": "Ajouter à l'ISO",
        "tb_extract": "Extraire",
        "tb_mkdir": "Nouveau dossier ISO",
        "tb_del": "Supprimer élément ISO",
        "badge_new": "État : Nouvelle image",
        "badge_boot": "ISO Amorçable (Bootable)",
        "badge_noboot": "Non amorçable",
        "pane_iso": "Contenu ISO (Haut) - Glisser vers le bas pour extraire",
        "pane_local": "Explorateur local (Bas) - Glisser vers le haut pour ajouter",
        "btn_up": "Parent",
        "col_name": "Nom",
        "col_size": "Taille (Octets)",
        "col_type": "Type",
        "col_status": "État",
        "type_dir": "Dossier",
        "type_file": "Fichier",
        "status_orig": "Original",
        "status_added": "Ajouté(+)",
        "status_newdir": "Nouveau(+)",
        "ready": "Prêt (Glisser-déposer bidirectionnel actif)",
        "msg_new": "Nouveau projet ISO vide créé.",
        "msg_analyzing": "Analyse de l'ISO en arrière-plan...",
        "msg_opened": "Ouvert",
        "msg_building": "Création de l'ISO amorçable... Veuillez patienter.",
        "msg_saved": "ISO enregistré avec succès.",
        "msg_extracting": "Extraction en arrière-plan...",
        "msg_extracted": "Extrait vers",
        "msg_busy": "Une tâche est déjà en cours en arrière-plan.",
        "msg_pending_extract": "Impossible d'extraire des éléments non enregistrés.",
        "msg_select_local": "Sélectionnez des fichiers ou dossiers dans le volet local.",
        "dlg_mkdir_title": "Nouveau dossier",
        "dlg_mkdir_prompt": "Entrez le nom du nouveau dossier :",
        "dnd_to_iso": "+ Ajouter à l'ISO",
        "dnd_to_local": "↓ Extraire en local",
        "err_dep": "'xorriso' n'est pas installé.\nExécutez 'sudo apt install xorriso'.",
    },
    "ru": {
        "lang_name": "Русский (Russian)",
        "menu_file": "Файл(F)",
        "new_iso": "Новый образ ISO",
        "open_iso": "Открыть...",
        "save_iso": "Сохранить",
        "save_as": "Сохранить как...",
        "exit": "Выход",
        "menu_action": "Действия(A)",
        "add_files": "Добавить файлы...",
        "add_folder": "Добавить папку...",
        "new_folder": "Создать папку",
        "delete_item": "Удалить выбранное",
        "extract_item": "Извлечь локально...",
        "menu_boot": "Загрузка(B)",
        "load_boot": "Загрузить файл загрузки...",
        "save_boot": "Извлечь файл загрузки...",
        "menu_lang": "Язык(L) / Language",
        "tb_new": "Создать",
        "tb_open": "Открыть",
        "tb_save": "Сохранить",
        "tb_add_local": "Добавить в ISO",
        "tb_extract": "Извлечь",
        "tb_mkdir": "Новая папка ISO",
        "tb_del": "Удалить из ISO",
        "badge_new": "Статус: Новый образ",
        "badge_boot": "Загрузочный ISO",
        "badge_noboot": "Незагрузочный ISO",
        "pane_iso": "Содержимое ISO (Верх) - Перетащите вниз для извлечения",
        "pane_local": "Локальный проводник (Низ) - Перетащите вверх для добавления",
        "btn_up": "Вверх",
        "col_name": "Имя",
        "col_size": "Размер (Байт)",
        "col_type": "Тип",
        "col_status": "Статус",
        "type_dir": "Папка",
        "type_file": "Файл",
        "status_orig": "Оригинал",
        "status_added": "Добавлен(+)",
        "status_newdir": "Новая(+)",
        "ready": "Готово (Поддерживается перетаскивание)",
        "msg_new": "Создан новый пустой проект ISO.",
        "msg_analyzing": "Анализ ISO в фоновом режиме...",
        "msg_opened": "Открыто",
        "msg_building": "Сборка загрузочного ISO... Пожалуйста, подождите.",
        "msg_saved": "Образ ISO успешно сохранен.",
        "msg_extracting": "Извлечение файлов...",
        "msg_extracted": "Извлечено в",
        "msg_busy": "Выполняется фоновая задача. Пожалуйста, подождите.",
        "msg_pending_extract": "Нельзя извлечь несохраненные элементы. Сначала сохраните ISO.",
        "msg_select_local": "Выберите файлы или папки на нижней локальной панели.",
        "dlg_mkdir_title": "Новая папка",
        "dlg_mkdir_prompt": "Введите имя новой папки:",
        "dnd_to_iso": "+ Добавить в ISO",
        "dnd_to_local": "↓ Извлечь локально",
        "err_dep": "Пакет 'xorriso' не установлен.\nВыполните 'sudo apt install xorriso'.",
    },
    "es": {
        "lang_name": "Español (Spanish)",
        "menu_file": "Archivo(F)",
        "new_iso": "Nueva imagen ISO",
        "open_iso": "Abrir...",
        "save_iso": "Guardar",
        "save_as": "Guardar como...",
        "exit": "Salir",
        "menu_action": "Acciones(A)",
        "add_files": "Añadir archivos...",
        "add_folder": "Añadir carpeta...",
        "new_folder": "Nueva carpeta",
        "delete_item": "Eliminar selección",
        "extract_item": "Extraer a local...",
        "menu_boot": "Arranque(B)",
        "load_boot": "Cargar archivo de arranque...",
        "save_boot": "Extraer archivo de arranque...",
        "menu_lang": "Idioma(L) / Language",
        "tb_new": "Nuevo",
        "tb_open": "Abrir",
        "tb_save": "Guardar",
        "tb_add_local": "Añadir a ISO",
        "tb_extract": "Extraer",
        "tb_mkdir": "Nueva carpeta ISO",
        "tb_del": "Eliminar elemento ISO",
        "badge_new": "Estado: Nueva imagen",
        "badge_boot": "ISO Autoarrancable (Bootable)",
        "badge_noboot": "No arrancable",
        "pane_iso": "Contenido ISO (Arriba) - Arrastrar abajo para extraer",
        "pane_local": "Explorador local (Abajo) - Arrastrar arriba para añadir",
        "btn_up": "Subir",
        "col_name": "Nombre",
        "col_size": "Tamaño (Bytes)",
        "col_type": "Tipo",
        "col_status": "Estado",
        "type_dir": "Carpeta",
        "type_file": "Archivo",
        "status_orig": "Original",
        "status_added": "Añadido(+)",
        "status_newdir": "Nueva(+)",
        "ready": "Listo (Arrastrar y soltar bidireccional activo)",
        "msg_new": "Nuevo proyecto ISO vacío creado.",
        "msg_analyzing": "Analizando ISO en segundo plano...",
        "msg_opened": "Abierto",
        "msg_building": "Construyendo ISO arrancable... Por favor espere.",
        "msg_saved": "ISO guardado correctamente.",
        "msg_extracting": "Extrayendo archivos...",
        "msg_extracted": "Extraído en",
        "msg_busy": "Hay una tarea en segundo plano en curso. Espere por favor.",
        "msg_pending_extract": "No se pueden extraer elementos sin guardar.",
        "msg_select_local": "Seleccione archivos o carpetas en el panel local inferior.",
        "dlg_mkdir_title": "Nueva carpeta",
        "dlg_mkdir_prompt": "Introduzca el nombre de la carpeta:",
        "dnd_to_iso": "+ Añadir a ISO",
        "dnd_to_local": "↓ Extraer a local",
        "err_dep": "'xorriso' no está instalado.\nEjecute 'sudo apt install xorriso'.",
    },
}


class XorrisoBackend:
    """xorriso CLI 래퍼: 부팅 정보를 보존하며 ISO를 분석, 수정, 추출합니다."""

    @staticmethod
    def check_installed():
        return shutil.which("xorriso") is not None

    @staticmethod
    def inspect_iso(iso_path):
        boot_cmd = ["xorriso", "-indev", iso_path, "-report_el_torito", "plain"]
        boot_res = subprocess.run(boot_cmd, capture_output=True, text=True)
        boot_output = boot_res.stdout + boot_res.stderr
        is_bootable = "El Torito boot img" in boot_output or "System area summary" in boot_output

        find_cmd = ["xorriso", "-indev", iso_path, "-find", "/", "-exec", "lsdl"]
        find_res = subprocess.run(find_cmd, capture_output=True, text=True)

        entries = {}
        pattern = re.compile(
            r"^([d\-l])[rwxstST\-]{9}\s+\d+\s+\S+\s+\S+\s+(\d+)\s+([A-Za-z]+\s+\d+\s+[\d:]+)\s+'(.*)'$"
        )

        for line in find_res.stdout.splitlines():
            match = pattern.match(line.strip())
            if not match:
                continue
            ftype, size, mtime, full_path = match.groups()
            if full_path == "/":
                continue

            is_dir = ftype == "d"
            parent = os.path.dirname(full_path)
            name = os.path.basename(full_path)
            entries[full_path] = {
                "name": name,
                "parent": parent,
                "is_dir": is_dir,
                "size": int(size),
                "date": mtime,
                "status_key": "status_orig",
            }

        return is_bootable, entries

    @staticmethod
    def build_iso(source_iso, output_iso, operations, volume_id=None, boot_img=None):
        cmd = ["xorriso"]
        if source_iso:
            cmd.extend(["-indev", source_iso])

        temp_fd, temp_iso = tempfile.mkstemp(suffix=".iso", dir=os.path.dirname(output_iso))
        os.close(temp_fd)
        os.remove(temp_iso)

        cmd.extend(["-outdev", temp_iso])
        if volume_id:
            cmd.extend(["-volid", volume_id])

        for op in operations:
            action = op["action"]
            if action == "add":
                cmd.extend(["-map", op["local_path"], op["iso_path"]])
            elif action == "remove":
                cmd.extend(["-rm_r", op["iso_path"]])
            elif action == "mkdir":
                cmd.extend(["-mkdir", op["iso_path"]])

        if source_iso:
            cmd.extend(["-boot_image", "any", "replay"])
        elif boot_img:
            cmd.extend([
                "-map", boot_img, "/boot.img",
                "-boot_image", "isolinux", "bin_path=/boot.img",
                "-boot_image", "any", "emul_type=no_emulation"
            ])

        cmd.extend(["-commit"])

        try:
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                if os.path.exists(temp_iso):
                    os.remove(temp_iso)
                raise RuntimeError(res.stderr)
            shutil.move(temp_iso, output_iso)
        except Exception as e:
            if os.path.exists(temp_iso):
                os.remove(temp_iso)
            raise e

    @staticmethod
    def extract_items(iso_path, iso_paths, target_local_dir):
        cmd = ["xorriso", "-osirrox", "on", "-indev", iso_path]
        for ipath in iso_paths:
            dest = os.path.join(target_local_dir, os.path.basename(ipath))
            cmd.extend(["-extract", ipath, dest])

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr)

    @staticmethod
    def extract_boot_image(iso_path, save_path):
        cmd = [
            "xorriso", "-indev", iso_path,
            "-extract_boot_images", os.path.dirname(save_path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(res.stderr)


class PyUltraISOApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang = "ko"
        self.title("PyUltraISO - Bootable ISO Editor for Linux")
        self.geometry("1150x750")

        # 상태 변수
        self.current_iso = None
        self.is_bootable = False
        self.iso_entries = {}
        self.operations = []
        self.current_iso_dir = "/"
        self.current_local_dir = os.path.expanduser("~")
        self.custom_boot_img = None
        self.is_busy = False  # 백그라운드 작업 실행 여부 플래그

        # 내부 드래그 앤 드롭 상태 변수
        self.drag_source = None
        self.drag_items = []
        self.drag_start_xy = (0, 0)
        self.is_dragging = False
        self.drag_tooltip = None

        self._configure_styles()
        self._check_dependencies()
        self._setup_ui()
        self._bind_dnd_events()

        self.refresh_local_tree()
        self.load_local_dir(self.current_local_dir)
        self.refresh_iso_view()

    def t(self, key):
        return TRANSLATIONS[self.lang].get(key, key)

    def _configure_styles(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=10)
        self.option_add("*Font", default_font)

        line_height = default_font.metrics("linespace")
        safe_row_height = max(int(line_height * 1.6), 28)

        style.configure("Treeview", font=default_font, rowheight=safe_row_height)
        style.configure("Treeview.Heading", font=(default_font.actual("family"), 10, "bold"), padding=(4, 6))

    def _check_dependencies(self):
        if not XorrisoBackend.check_installed():
            messagebox.showerror("Error", self.t("err_dep"))
            self.destroy()

    def _setup_ui(self):
        self.menubar = tk.Menu(self)
        self.config(menu=self.menubar)

        # 툴바
        toolbar = ttk.Frame(self, padding=(6, 4))
        toolbar.pack(side=tk.TOP, fill=tk.X)

        self.btn_new = ttk.Button(toolbar, command=self.new_iso)
        self.btn_new.pack(side=tk.LEFT, padx=2)

        self.btn_open = ttk.Button(toolbar, command=self.open_iso)
        self.btn_open.pack(side=tk.LEFT, padx=2)

        self.btn_save = ttk.Button(toolbar, command=self.save_iso)
        self.btn_save.pack(side=tk.LEFT, padx=2)

        ttk.Separator(toolbar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=6)

        self.btn_add_local = ttk.Button(toolbar, command=self.add_from_local_pane)
        self.btn_add_local.pack(side=tk.LEFT, padx=2)

        self.btn_extract = ttk.Button(toolbar, command=self.extract_selected_iso_items)
        self.btn_extract.pack(side=tk.LEFT, padx=2)

        self.btn_mkdir = ttk.Button(toolbar, command=self.create_iso_folder)
        self.btn_mkdir.pack(side=tk.LEFT, padx=2)

        self.btn_del = ttk.Button(toolbar, command=self.delete_selected_iso_items)
        self.btn_del.pack(side=tk.LEFT, padx=2)

        self.toolbar_buttons = [
            self.btn_new, self.btn_open, self.btn_save,
            self.btn_add_local, self.btn_extract, self.btn_mkdir, self.btn_del
        ]

        self.boot_badge = ttk.Label(toolbar, font=("Sans", 10, "bold"), foreground="gray")
        self.boot_badge.pack(side=tk.RIGHT, padx=10)

        # 메인 상·하단 4분할 패널
        v_paned = ttk.PanedWindow(self, orient=tk.VERTICAL)
        v_paned.pack(fill=tk.BOTH, expand=True, padx=6, pady=3)

        # 상단: ISO 영역
        self.iso_frame = ttk.LabelFrame(v_paned)
        v_paned.add(self.iso_frame, weight=1)

        iso_top_bar = ttk.Frame(self.iso_frame)
        iso_top_bar.pack(fill=tk.X, padx=4, pady=3)
        self.btn_iso_up = ttk.Button(iso_top_bar, command=self.iso_go_up)
        self.btn_iso_up.pack(side=tk.LEFT)
        self.iso_path_var = tk.StringVar(value="/")
        ttk.Entry(iso_top_bar, textvariable=self.iso_path_var, state="readonly").pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=4
        )

        iso_h_paned = ttk.PanedWindow(self.iso_frame, orient=tk.HORIZONTAL)
        iso_h_paned.pack(fill=tk.BOTH, expand=True)

        self.iso_tree = ttk.Treeview(iso_h_paned, show="tree")
        self.iso_tree.bind("<<TreeviewSelect>>", self.on_iso_tree_select)
        iso_h_paned.add(self.iso_tree, weight=1)

        iso_cols = ("name", "size", "type", "status")
        self.iso_list = ttk.Treeview(iso_h_paned, columns=iso_cols, show="headings")
        self.iso_list.column("name", width=340)
        self.iso_list.column("size", width=120, anchor=tk.E)
        self.iso_list.column("type", width=100, anchor=tk.CENTER)
        self.iso_list.column("status", width=110, anchor=tk.CENTER)
        self.iso_list.bind("<Double-1>", self.on_iso_list_double_click)
        iso_h_paned.add(self.iso_list, weight=3)

        # 하단: 로컬 영역
        self.local_frame = ttk.LabelFrame(v_paned)
        v_paned.add(self.local_frame, weight=1)

        local_top_bar = ttk.Frame(self.local_frame)
        local_top_bar.pack(fill=tk.X, padx=4, pady=3)
        self.btn_local_up = ttk.Button(local_top_bar, command=self.local_go_up)
        self.btn_local_up.pack(side=tk.LEFT)
        self.local_path_var = tk.StringVar(value=self.current_local_dir)
        ttk.Entry(local_top_bar, textvariable=self.local_path_var, state="readonly").pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=4
        )

        local_h_paned = ttk.PanedWindow(self.local_frame, orient=tk.HORIZONTAL)
        local_h_paned.pack(fill=tk.BOTH, expand=True)

        self.local_tree = ttk.Treeview(local_h_paned, show="tree")
        self.local_tree.bind("<<TreeviewSelect>>", self.on_local_tree_select)
        local_h_paned.add(self.local_tree, weight=1)

        local_cols = ("name", "size", "type")
        self.local_list = ttk.Treeview(local_h_paned, columns=local_cols, show="headings")
        self.local_list.column("name", width=360)
        self.local_list.column("size", width=130, anchor=tk.E)
        self.local_list.column("type", width=110, anchor=tk.CENTER)
        self.local_list.bind("<Double-1>", self.on_local_list_double_click)
        local_h_paned.add(self.local_list, weight=3)

        # 하단 상태바 + 진행률 바(Progressbar)
        status_frame = ttk.Frame(self, relief=tk.SUNKEN, padding=(6, 2))
        status_frame.pack(side=tk.BOTTOM, fill=tk.X)

        self.status_var = tk.StringVar()
        status_label = ttk.Label(status_frame, textvariable=self.status_var, anchor=tk.W)
        status_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.progress = ttk.Progressbar(status_frame, mode="indeterminate", length=220)
        # 평소에는 숨겨두고 백그라운드 작업 시에만 pack()으로 표시

        self.apply_language("ko")

    # ================= 백그라운드 작업 제어 (스레딩 & 진행률 바) =================
    def _set_busy(self, busy, status_text=None):
        """백그라운드 작업 시작/종료 시 진행률 바 표시 및 UI 안전 잠금"""
        self.is_busy = busy
        state = tk.DISABLED if busy else tk.NORMAL
        for btn in self.toolbar_buttons:
            btn.config(state=state)

        if busy:
            self.config(cursor="watch")
            if status_text:
                self.status_var.set(status_text)
            self.progress.pack(side=tk.RIGHT, padx=(8, 2))
            self.progress.start(12)
        else:
            self.config(cursor="")
            self.progress.stop()
            self.progress.pack_forget()
            if status_text:
                self.status_var.set(status_text)

    def _run_in_background(self, status_text, worker_fn, on_success=None):
        """무거운 xorriso 작업을 백그라운드 스레드에서 비동기 실행"""
        if self.is_busy:
            messagebox.showinfo("Info", self.t("msg_busy"))
            return

        self._set_busy(True, status_text)

        def thread_target():
            try:
                result = worker_fn()
                self.after(0, lambda: self._handle_worker_done(result, on_success))
            except Exception as err:
                self.after(0, lambda e=err: self._handle_worker_error(e))

        threading.Thread(target=thread_target, daemon=True).start()

    def _handle_worker_done(self, result, on_success):
        self._set_busy(False)
        if on_success:
            on_success(result)

    def _handle_worker_error(self, error):
        self._set_busy(False, self.t("ready"))
        messagebox.showerror("Error", str(error))

    # ================= 양방향 드래그 앤 드롭 엔진 =================
    def _bind_dnd_events(self):
        self.iso_list.bind("<ButtonPress-1>", lambda e: self._on_drag_start(e, "iso"), add="+")
        self.iso_list.bind("<B1-Motion>", self._on_drag_motion, add="+")
        self.iso_list.bind("<ButtonRelease-1>", self._on_drag_release, add="+")

        self.local_list.bind("<ButtonPress-1>", lambda e: self._on_drag_start(e, "local"), add="+")
        self.local_list.bind("<B1-Motion>", self._on_drag_motion, add="+")
        self.local_list.bind("<ButtonRelease-1>", self._on_drag_release, add="+")

    def _on_drag_start(self, event, source_pane):
        if self.is_busy:
            return
        widget = self.iso_list if source_pane == "iso" else self.local_list
        clicked_row = widget.identify_row(event.y)
        if not clicked_row:
            self.drag_source = None
            return

        current_sel = widget.selection()
        if clicked_row not in current_sel:
            widget.selection_set(clicked_row)
            current_sel = (clicked_row,)

        self.drag_source = source_pane
        self.drag_items = [widget.item(iid, "values")[0] for iid in current_sel]
        self.drag_start_xy = (event.x_root, event.y_root)
        self.is_dragging = False

    def _on_drag_motion(self, event):
        if not self.drag_source or not self.drag_items or self.is_busy:
            return

        dx = abs(event.x_root - self.drag_start_xy[0])
        dy = abs(event.y_root - self.drag_start_xy[1])
        if not self.is_dragging and (dx > 8 or dy > 8):
            self.is_dragging = True
            self._create_drag_tooltip()

        if self.is_dragging and self.drag_tooltip:
            target_widget = self.winfo_containing(event.x_root, event.y_root)
            action_hint = ""
            bg_color = "#333333"

            if self.drag_source == "local" and self._is_descendant(target_widget, self.iso_frame):
                action_hint = f" [{self.t('dnd_to_iso')}]"
                bg_color = "#1b5e20"
            elif self.drag_source == "iso" and self._is_descendant(target_widget, self.local_frame):
                action_hint = f" [{self.t('dnd_to_local')}]"
                bg_color = "#0d47a1"

            count = len(self.drag_items)
            label_text = self.drag_items[0] if count == 1 else f"{self.drag_items[0]} (+{count - 1})"
            self.drag_tooltip_label.config(text=f"{label_text}{action_hint}", bg=bg_color)
            self.drag_tooltip.geometry(f"+{event.x_root + 14}+{event.y_root + 14}")

    def _on_drag_release(self, event):
        if self.is_dragging and self.drag_source and self.drag_items and not self.is_busy:
            target_widget = self.winfo_containing(event.x_root, event.y_root)

            # 하단(로컬) -> 상단(ISO) 드롭
            if self.drag_source == "local" and self._is_descendant(target_widget, self.iso_frame):
                target_iso_dir = self.current_iso_dir
                if target_widget == self.iso_tree:
                    rel_y = event.y_root - self.iso_tree.winfo_rooty()
                    hovered_iid = self.iso_tree.identify_row(rel_y)
                    if hovered_iid:
                        target_iso_dir = hovered_iid

                for name in self.drag_items:
                    local_full = os.path.join(self.current_local_dir, name)
                    self._queue_add_item(local_full, target_dir=target_iso_dir)
                self.refresh_iso_view()

            # 상단(ISO) -> 하단(로컬) 드롭 (백그라운드 추출 실행)
            elif self.drag_source == "iso" and self._is_descendant(target_widget, self.local_frame):
                target_local_dir = self.current_local_dir
                if target_widget == self.local_tree:
                    rel_y = event.y_root - self.local_tree.winfo_rooty()
                    hovered_iid = self.local_tree.identify_row(rel_y)
                    if hovered_iid and os.path.isdir(hovered_iid):
                        target_local_dir = hovered_iid

                self._perform_extract(self.drag_items, target_local_dir)

        self._destroy_drag_tooltip()
        self.drag_source = None
        self.drag_items = []
        self.is_dragging = False

    def _is_descendant(self, widget, ancestor):
        while widget is not None:
            if widget == ancestor:
                return True
            widget = widget.master
        return False

    def _create_drag_tooltip(self):
        if self.drag_tooltip:
            return
        self.drag_tooltip = tk.Toplevel(self)
        self.drag_tooltip.wm_overrideredirect(True)
        self.drag_tooltip.attributes("-topmost", True)
        self.drag_tooltip_label = tk.Label(
            self.drag_tooltip,
            text="",
            fg="white",
            bg="#333333",
            padx=8,
            pady=4,
            font=("Sans", 9, "bold"),
            relief=tk.SOLID,
            borderwidth=1
        )
        self.drag_tooltip_label.pack()

    def _destroy_drag_tooltip(self):
        if self.drag_tooltip:
            self.drag_tooltip.destroy()
            self.drag_tooltip = None

    # ================= 다국어 UI 갱신 =================
    def apply_language(self, lang_code):
        self.lang = lang_code
        self.menubar.delete(0, tk.END)

        file_menu = tk.Menu(self.menubar, tearoff=0)
        file_menu.add_command(label=self.t("new_iso"), command=self.new_iso)
        file_menu.add_command(label=self.t("open_iso"), command=self.open_iso)
        file_menu.add_separator()
        file_menu.add_command(label=self.t("save_iso"), command=self.save_iso)
        file_menu.add_command(label=self.t("save_as"), command=self.save_iso_as)
        file_menu.add_separator()
        file_menu.add_command(label=self.t("exit"), command=self.quit)
        self.menubar.add_cascade(label=self.t("menu_file"), menu=file_menu)

        action_menu = tk.Menu(self.menubar, tearoff=0)
        action_menu.add_command(label=self.t("add_files"), command=self.add_files_dialog)
        action_menu.add_command(label=self.t("add_folder"), command=self.add_folder_dialog)
        action_menu.add_command(label=self.t("extract_item"), command=self.extract_selected_iso_items)
        action_menu.add_separator()
        action_menu.add_command(label=self.t("new_folder"), command=self.create_iso_folder)
        action_menu.add_command(label=self.t("delete_item"), command=self.delete_selected_iso_items)
        self.menubar.add_cascade(label=self.t("menu_action"), menu=action_menu)

        boot_menu = tk.Menu(self.menubar, tearoff=0)
        boot_menu.add_command(label=self.t("load_boot"), command=self.load_boot_file)
        boot_menu.add_command(label=self.t("save_boot"), command=self.save_boot_file)
        self.menubar.add_cascade(label=self.t("menu_boot"), menu=boot_menu)

        lang_menu = tk.Menu(self.menubar, tearoff=0)
        for code, data in TRANSLATIONS.items():
            lang_menu.add_command(
                label=data["lang_name"],
                command=lambda c=code: self.apply_language(c)
            )
        self.menubar.add_cascade(label=self.t("menu_lang"), menu=lang_menu)

        self.btn_new.config(text=self.t("tb_new"))
        self.btn_open.config(text=self.t("tb_open"))
        self.btn_save.config(text=self.t("tb_save"))
        self.btn_add_local.config(text=self.t("tb_add_local"))
        self.btn_extract.config(text=self.t("tb_extract"))
        self.btn_mkdir.config(text=self.t("tb_mkdir"))
        self.btn_del.config(text=self.t("tb_del"))

        self.iso_frame.config(text=self.t("pane_iso"))
        self.local_frame.config(text=self.t("pane_local"))
        self.btn_iso_up.config(text=self.t("btn_up"))
        self.btn_local_up.config(text=self.t("btn_up"))

        self.iso_list.heading("name", text=self.t("col_name"))
        self.iso_list.heading("size", text=self.t("col_size"))
        self.iso_list.heading("type", text=self.t("col_type"))
        self.iso_list.heading("status", text=self.t("col_status"))

        self.local_list.heading("name", text=self.t("col_name"))
        self.local_list.heading("size", text=self.t("col_size"))
        self.local_list.heading("type", text=self.t("col_type"))

        self.update_boot_badge()
        self.refresh_iso_view()
        self.load_local_dir(self.current_local_dir)
        if not self.is_busy:
            self.status_var.set(self.t("ready"))

    # ================= ISO 관리 기능 (비동기 처리) =================
    def new_iso(self):
        if self.is_busy:
            return
        self.current_iso = None
        self.is_bootable = False
        self.custom_boot_img = None
        self.iso_entries = {}
        self.operations = []
        self.current_iso_dir = "/"
        self.update_boot_badge()
        self.refresh_iso_view()
        self.status_var.set(self.t("msg_new"))

    def open_iso(self):
        if self.is_busy:
            return
        path = filedialog.askopenfilename(
            title=self.t("open_iso"),
            filetypes=[("ISO", "*.iso *.ISO"), ("All Files", "*.*")]
        )
        if not path:
            return

        def worker():
            return XorrisoBackend.inspect_iso(path)

        def on_done(res):
            is_boot, entries = res
            self.current_iso = path
            self.is_bootable = is_boot
            self.custom_boot_img = None
            self.iso_entries = entries
            self.operations = []
            self.current_iso_dir = "/"
            self.update_boot_badge()
            self.refresh_iso_view()
            self.status_var.set(f"{self.t('msg_opened')}: {path}")

        self._run_in_background(
            status_text=f"{self.t('msg_analyzing')} ({os.path.basename(path)})",
            worker_fn=worker,
            on_success=on_done
        )

    def save_iso(self):
        if self.is_busy:
            return
        if not self.current_iso:
            self.save_iso_as()
            return
        self._execute_build(self.current_iso)

    def save_iso_as(self):
        if self.is_busy:
            return
        path = filedialog.asksaveasfilename(
            title=self.t("save_as"),
            defaultextension=".iso",
            filetypes=[("ISO", "*.iso")]
        )
        if not path:
            return
        self._execute_build(path)

    def _execute_build(self, output_path):
        if not self.current_iso and not self.operations:
            return

        src_iso = self.current_iso
        ops_snapshot = list(self.operations)
        boot_img = self.custom_boot_img

        def worker():
            XorrisoBackend.build_iso(
                source_iso=src_iso,
                output_iso=output_path,
                operations=ops_snapshot,
                boot_img=boot_img
            )
            return XorrisoBackend.inspect_iso(output_path)

        def on_done(res):
            is_boot, entries = res
            self.current_iso = output_path
            self.is_bootable = is_boot
            self.iso_entries = entries
            self.operations = []
            self.update_boot_badge()
            self.refresh_iso_view()
            self.status_var.set(f"{self.t('msg_saved')} ({output_path})")
            messagebox.showinfo("OK", f"{self.t('msg_saved')}\n{output_path}")

        self._run_in_background(
            status_text=self.t("msg_building"),
            worker_fn=worker,
            on_success=on_done
        )

    def update_boot_badge(self):
        if self.is_bootable or self.custom_boot_img:
            self.boot_badge.config(text=f"[OK] {self.t('badge_boot')}", foreground="green")
        elif self.current_iso:
            self.boot_badge.config(text=f"[!] {self.t('badge_noboot')}", foreground="orange")
        else:
            self.boot_badge.config(text=self.t("badge_new"), foreground="gray")

    # ================= 추가 / 추출 / 편집 기능 =================
    def add_from_local_pane(self):
        if self.is_busy:
            return
        selected = self.local_list.selection()
        if not selected:
            messagebox.showinfo("Info", self.t("msg_select_local"))
            return

        for item_id in selected:
            name = self.local_list.item(item_id, "values")[0]
            local_full = os.path.join(self.current_local_dir, name)
            self._queue_add_item(local_full)

        self.refresh_iso_view()

    def add_files_dialog(self):
        if self.is_busy:
            return
        files = filedialog.askopenfilenames(title=self.t("add_files"))
        for f in files:
            self._queue_add_item(f)
        self.refresh_iso_view()

    def add_folder_dialog(self):
        if self.is_busy:
            return
        folder = filedialog.askdirectory(title=self.t("add_folder"))
        if folder:
            self._queue_add_item(folder)
            self.refresh_iso_view()

    def _queue_add_item(self, local_path, target_dir=None):
        dest_dir = target_dir if target_dir else self.current_iso_dir
        name = os.path.basename(local_path)
        iso_target = os.path.join(dest_dir, name).replace("\\", "/")
        is_dir = os.path.isdir(local_path)
        size = 0 if is_dir else os.path.getsize(local_path)

        self.operations.append({
            "action": "add",
            "local_path": local_path,
            "iso_path": iso_target
        })

        self.iso_entries[iso_target] = {
            "name": name,
            "parent": dest_dir,
            "is_dir": is_dir,
            "size": size,
            "date": "-",
            "status_key": "status_added"
        }
        self.status_var.set(f"+ {iso_target}")

    def extract_selected_iso_items(self):
        if self.is_busy:
            return
        selected = self.iso_list.selection()
        if not selected:
            return
        names = [self.iso_list.item(iid, "values")[0] for iid in selected]
        self._perform_extract(names, self.current_local_dir)

    def _perform_extract(self, item_names, target_local_dir):
        if not self.current_iso:
            messagebox.showwarning("Warning", self.t("msg_pending_extract"))
            return

        iso_paths_to_extract = []
        for name in item_names:
            full_iso_path = os.path.join(self.current_iso_dir, name).replace("\\", "/")
            entry = self.iso_entries.get(full_iso_path)
            if entry and entry["status_key"] != "status_orig":
                messagebox.showwarning("Warning", self.t("msg_pending_extract"))
                return
            iso_paths_to_extract.append(full_iso_path)

        src_iso = self.current_iso

        def worker():
            XorrisoBackend.extract_items(src_iso, iso_paths_to_extract, target_local_dir)

        def on_done(_):
            if target_local_dir == self.current_local_dir:
                self.load_local_dir(self.current_local_dir)
            self.status_var.set(f"{self.t('msg_extracted')}: {target_local_dir}")

        self._run_in_background(
            status_text=self.t("msg_extracting"),
            worker_fn=worker,
            on_success=on_done
        )

    def create_iso_folder(self):
        if self.is_busy:
            return
        folder_name = simpledialog.askstring(self.t("dlg_mkdir_title"), self.t("dlg_mkdir_prompt"))
        if not folder_name:
            return
        iso_target = os.path.join(self.current_iso_dir, folder_name).replace("\\", "/")
        self.operations.append({"action": "mkdir", "iso_path": iso_target})
        self.iso_entries[iso_target] = {
            "name": folder_name,
            "parent": self.current_iso_dir,
            "is_dir": True,
            "size": 0,
            "date": "-",
            "status_key": "status_newdir"
        }
        self.refresh_iso_view()

    def delete_selected_iso_items(self):
        if self.is_busy:
            return
        selected = self.iso_list.selection()
        if not selected:
            return
        for item_id in selected:
            name = self.iso_list.item(item_id, "values")[0]
            iso_target = os.path.join(self.current_iso_dir, name).replace("\\", "/")
            self.operations.append({"action": "remove", "iso_path": iso_target})
            to_del = [k for k in self.iso_entries if k == iso_target or k.startswith(iso_target + "/")]
            for k in to_del:
                del self.iso_entries[k]
        self.refresh_iso_view()

    def load_boot_file(self):
        if self.is_busy:
            return
        path = filedialog.askopenfilename(
            title=self.t("load_boot"),
            filetypes=[("Boot Image", "*.img *.bif *.bin"), ("All Files", "*.*")]
        )
        if path:
            self.custom_boot_img = path
            self.update_boot_badge()

    def save_boot_file(self):
        if self.is_busy or not self.current_iso or not self.is_bootable:
            return
        folder = filedialog.askdirectory(title=self.t("save_boot"))
        if not folder:
            return
        try:
            XorrisoBackend.extract_boot_image(self.current_iso, os.path.join(folder, "boot.img"))
            messagebox.showinfo("OK", folder)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ================= UI 뷰 갱신 (상단 ISO) =================
    def refresh_iso_view(self):
        self.iso_path_var.set(self.current_iso_dir)

        self.iso_tree.delete(*self.iso_tree.get_children())
        self.iso_tree.insert("", "end", iid="/", text="/ (Root)", open=True)

        dirs = sorted([k for k, v in self.iso_entries.items() if v["is_dir"]])
        for d in dirs:
            parent = self.iso_entries[d]["parent"]
            if self.iso_tree.exists(parent):
                self.iso_tree.insert(parent, "end", iid=d, text="[D] " + self.iso_entries[d]["name"])

        self.iso_list.delete(*self.iso_list.get_children())
        children = [v for v in self.iso_entries.values() if v["parent"] == self.current_iso_dir]
        children.sort(key=lambda x: (not x["is_dir"], x["name"].lower()))

        for item in children:
            ftype = self.t("type_dir") if item["is_dir"] else self.t("type_file")
            size_str = "-" if item["is_dir"] else f"{item['size']:,}"
            status_str = self.t(item["status_key"])
            self.iso_list.insert("", "end", values=(item["name"], size_str, ftype, status_str))

    def on_iso_tree_select(self, event):
        sel = self.iso_tree.selection()
        if sel:
            self.current_iso_dir = sel[0]
            self.refresh_iso_view()

    def on_iso_list_double_click(self, event):
        sel = self.iso_list.selection()
        if not sel:
            return
        name, _, ftype, _ = self
        # (상단 잘린 메서드 내부 코드)
        name, _, ftype = self.iso_list.item(sel[0], "values")
        if ftype == self.t("type_dir"):
            self.current_iso_dir = os.path.join(self.current_iso_dir, name).replace("\\", "/")
            self.refresh_iso_view()

    def iso_go_up(self):
        if self.current_iso_dir != "/":
            self.current_iso_dir = os.path.dirname(self.current_iso_dir)
            self.refresh_iso_view()

    # ================= UI 뷰 갱신 (하단 로컬) =================

    def refresh_local_tree(self):
        self.local_tree.delete(*self.local_tree.get_children())
        home = os.path.expanduser("~")
        roots = [("/", "/ (Root)"), (home, f"~ ({os.path.basename(home)})")]
        for path, label in roots:
            node = self.local_tree.insert("", "end", iid=path, text=label, open=(path == home))
            self._populate_local_subfolders(node, path)

    def _populate_local_subfolders(self, parent_node, path):
        try:
            for entry in sorted(os.scandir(path), key=lambda e: e.name.lower()):
                if entry.is_dir() and not entry.name.startswith("."):
                    nid = entry.path
                    if not self.local_tree.exists(nid):
                        self.local_tree.insert(parent_node, "end", iid=nid, text="[D] " + entry.name)
        except PermissionError:
            pass

    def load_local_dir(self, path):
        self.current_local_dir = path
        self.local_path_var.set(path)
        self.local_list.delete(*self.local_list.get_children())
        try:
            entries = list(os.scandir(path))
            entries.sort(key=lambda e: (not e.is_dir(), e.name.lower()))
            for e in entries:
                if e.name.startswith("."):
                    continue
                is_dir = e.is_dir()
                ftype = self.t("type_dir") if is_dir else self.t("type_file")
                size_str = "-" if is_dir else f"{e.stat().st_size:,}"
                self.local_list.insert("", "end", values=(e.name, size_str, ftype))
        except PermissionError:
            pass

    def on_local_tree_select(self, event):
        sel = self.local_tree.selection()
        if sel:
            path = sel[0]
            self._populate_local_subfolders(path, path)
            self.load_local_dir(path)

    def on_local_list_double_click(self, event):
        sel = self.local_list.selection()
        if not sel:
            return
        name, _, ftype = self.local_list.item(sel[0], "values")
        if ftype == self.t("type_dir"):
            self.load_local_dir(os.path.join(self.current_local_dir, name))

    def local_go_up(self):
        parent = os.path.dirname(self.current_local_dir)
        if parent and parent != self.current_local_dir:
            self.load_local_dir(parent)


if __name__ == "__main__":
    app = PyUltraISOApp()
    app.mainloop()


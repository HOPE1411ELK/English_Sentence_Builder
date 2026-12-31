import os, sys, time, random
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import pygame
import string

import threading
from gtts import gTTS
import hashlib  
import re
import shutil
import numpy as np
import json

import io
import math
import struct
import wave

class ToolTip:
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind("<Enter>", self.show, add="+")
        widget.bind("<Leave>", self.hide, add="+")
        widget.bind("<ButtonPress>", self.hide, add="+")

    def show(self, event=None):
        if self.tip_window or not self.widget.winfo_viewable():
            return
        x = self.widget.winfo_rootx() + 10
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6

        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        tw.attributes("-topmost", True)

        label = tk.Label(
            tw,
            text=self.text,
            background="#222222",
            foreground="#FFFFFF",
            relief="solid",
            borderwidth=1,
            padx=8,
            pady=4,
            font=("Meiryo UI", 20),
        )
        label.pack()

    def hide(self, event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None







start_time = None


# スクリプト（このpyファイル）が置いてあるフォルダの絶対パスを取得
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 各テキストファイルをスクリプトと同じフォルダに固定
MASTER_FILE = os.path.join(BASE_DIR, "master.txt")
ACTIVE_FILE = os.path.join(BASE_DIR, "active.txt")
ACQUIRED_FILE = os.path.join(BASE_DIR, "acquired.txt")

HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscores.json")


def initialize_files():
  if not os.path.exists(ACTIVE_FILE):
    if os.path.exists(MASTER_FILE):
      shutil.copyfile(MASTER_FILE, ACTIVE_FILE)
    else:
      print("Error: master.txt が見つかりません")
      return []
  with open(ACTIVE_FILE, "r", encoding="utf-8") as f:
    return [line.strip() for line in f if line.strip()]


def get_target_time(sentence):
  word_count = len(sentence.split())
  threshold_table = {
      2: 2.40,
      3: 3.10,
      4: 3.80,
      5: 4.60,
      6: 5.50,
      7: 6.40,
      8: 7.40,
      9: 8.50,
      10: 9.60,
      11: 10.80,
      12: 12.00,
      13: 13.30,
      14: 14.60,
      15: 16.00,
      16: 17.40,
      17: 18.90,
      18: 20.40,
      19: 22.00,
      20: 23.60,
  }

  if word_count <= 2:
    return 2.40
  elif word_count in threshold_table:
    return threshold_table[word_count]
  else:
    # 21語以降：20語（23.60s）を起点に、1語あたり +1.60s（認知0.25s + 探索0.90s + 操作0.45s）
    return 23.60 + (word_count - 20) * 1.60


def get_acquired_count():
  if not os.path.exists(ACQUIRED_FILE):
    return 0
  with open(ACQUIRED_FILE, "r", encoding="utf-8") as f:
    return sum(1 for line in f if line.strip())


def get_rank_info(acquired_count):
  ranks = [
      (3650, 13, "English Deity"),
      (3300, 12, "Language Beast"),
      (2850, 11, "Hyper Drive"),  # ★追加
      (2400, 10, "Sonic Fluent"),
      (2000, 9, "Instinct Master"),
      (1500, 8, "Speed Demon"),  # ★追加
      (1100, 7, "Lightning Speaker"),
      (800, 6, "Rapid Fire"),
      (550, 5, "Flash Striker"),  # ★追加
      (350, 4, "Instant Snapper"),
      (150, 3, "Reflex Gunner"),
      (50, 2, "Swift Starter"),
      (0, 1, "Stroller"),
  ]
  for threshold, rank_level, title in ranks:
    if acquired_count >= threshold:
      return {"rank": rank_level, "title": title, "count": acquired_count}
  return {"rank": 1, "title": "Stroller", "count": 0}


# -------------------- util --------------------
def resource_path(relative_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("`", "'")
    s = s.replace(".", "")
    s = " ".join(s.split())
    return s.strip().lower()


# -------------------- sounds --------------------
try:
    # buffer を既定より大きくして音声処理を安定させる
    pygame.mixer.init(buffer=4096)
    pygame.mixer.set_num_channels(32)  # 同時再生チャンネル数も増やす（任意）
except pygame.error as e:
    print(f"[AUDIO] mixer init error: {e}")

def _load_wav(path, vol=0.5):
    try:
        snd = pygame.mixer.Sound(path)
        snd.set_volume(vol)
        return snd
    except pygame.error:
        class _Dummy:
            def play(self): pass
            def set_volume(self, v): pass
        return _Dummy()


startsound    = _load_wav(resource_path("startsound.wav"), 0.8)
correctsound  = _load_wav(resource_path("correctsound.wav"), 0.8)
wrongsound    = _load_wav(resource_path("wrongsound.wav"), 0.8)
giveupsound   = _load_wav(resource_path("giveupsound.wav"), 0.8)
gameoversound = _load_wav(resource_path("gameoversound.wav"), 0.8)
gameendsound  = _load_wav(resource_path("gameendsound.wav"), 0.8)
shufflesound  = _load_wav(resource_path("shufflesound.wav"), 0.8)




# --- BGM 候補（曲のロードは再生時に行う） ---
bgm_candidates = [
    resource_path("battlebgm1.mp3"),
    resource_path("battlebgm1.mp3"),
    resource_path("battlebgm1.mp3"),
    resource_path("battlebgm1.mp3"),
    ]

bgm_files = [p for p in bgm_candidates if os.path.exists(p)]
if not bgm_files:
    print("[BGM] mp3 が見つかりません（スキップ）")



# -------------------- data --------------------

def load_sentences_from_file(filename):


# 【変更前】 if filename == "active.txt" and not os.path.exists("active.txt"):
    # 【変更後】渡されたファイル名（ACTIVE_FILE）が実在しない場合に作成する
    if not os.path.exists(filename):
        master_path = resource_path("master.txt")
        if not os.path.exists(master_path):
            master_path = MASTER_FILE

        if os.path.exists(master_path):
            shutil.copyfile(master_path, filename)
        else:
            messagebox.showerror(
                "ERROR",
                "master.txt が見つかりません。\n同じフォルダに master.txt を置いてください。",
            )
            return [], []
   

    sentences = []
    tags_list = []

    try:
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue

                # [MAIN|SUB], 英文 の形式にマッチするか判定
                match = re.match(r"^\[(.*?)\]\s*,\s*(.*)$", line)
                if match:
                    tags_part, sentence = match.groups()
                    tags = [t.strip() for t in tags_part.split("|") if t.strip()]
                    tags_list.append(tags)
                    sentences.append(sentence.strip())
                else:
                    # タグが無い旧形式の文が混ざっていても止まらないように救済
                    tags_list.append(["General"])
                    sentences.append(line)

        if not sentences:
            raise ValueError("File is empty")

        return sentences, tags_list

    except (FileNotFoundError, ValueError) as e:
        messagebox.showerror("ERROR", f"File read error: {e}")
        return [], []


# 読み込み実行（英文リストとタグリストの2つを同時に受け取る）
SENTENCE_FILE = ACTIVE_FILE
SENTENCES, SENTENCE_TAGS = load_sentences_from_file(SENTENCE_FILE)

if not SENTENCES:
    messagebox.showwarning(
        "WARNING",
        "The sentence list is empty. Please check your master.txt file.",
    )
    sys.exit(0)




# 難易度のデフォルト閾値（実装仕様）
EASY_MAX = 5       # <= 5 語 → easy
BEGINNER_MAX = 8       # <= 8 語 → Beginner
HIGH_BEGINNER_MIN = 8       # >= 8 語 → High_Beginner
HIGH_BEGINNER_MAX = 10       # <= 10 語 → High_Beginner
INTERMEDIATE_MIN = 11  # >= 11 語 → Intermediate
INTERMEDIATE_MAX = 12  # <= 12 語 → Intermediate
ADVANCED_MIN = 13          # >= 13 語 → Advanced
ADVANCED_MAX = 16          # >= 16 語 → Advanced

# -------------------- app --------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

BG = "#96E3E0"
CARD = "#D3EEEB"
TEXT = "#043D39"
PRIMARY = "#3CC07C"
PRIMARY_HOVER = "#31A37D"
RADIUS = 14
PAD = 12

# ------- 一括フォントスケール（ここだけ変えれば大きさが全体調整できます） -------
UI_SCALE = 1.0
def sz(base):  # baseに倍率を掛ける
    return max(10, int(base * UI_SCALE))

class ESBApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ENGLISH SENTENCE BUILDER")
        self.geometry("1160x800")

        # ① Tkが初期化された後 ← ここが重要
        self.challenge_mode = tk.IntVar(value=0)

        self.configure(fg_color=BG)
        # 追加: クラスの __init__ で
        self._in_tick = False
        # __init__ 冒頭のラベル作成前あたりに
        self.timer_text = tk.StringVar(value="TIME: 15:00")

        # __init__ 内に追加
        self.listening_mode = ctk.BooleanVar(value=False)

        # 命綱（+5〜+8秒延長）
        self.lifeline_left = 3
        self.lifeline_bonus = 5

        # 命綱（+5秒延長）の残り回数
        self.lifeline_left = 3


        # 1問ごとの制限時間（High_Beginner以上）
        self.round_time_limit = None
        self.round_time_left = 0
        self.round_timer_job = None
        self.round_time_limits = {
            "high_beginner": 19,
            "intermediate": 28,
            "advanced": 37,
        }





        # ---- fonts（主要ラベルはCTkFontで統一） ----
        self.font_title     = ctk.CTkFont(family="Yu Gothic UI", size=sz(20), weight="bold")
        self.font_timer     = ctk.CTkFont(family="Segoe UI",     size=sz(20), weight="bold")
        self.tile_font      = ctk.CTkFont(family="Yu Gothic UI", size=sz(28), weight="bold")  # タイル
        self.font_q_small   = ctk.CTkFont(family="Segoe UI",     size=sz(18))
        self.font_result    = ctk.CTkFont(family="Segoe UI",     size=sz(28), weight="bold")  # 回答欄（大）
        self.font_status    = ctk.CTkFont(family="Segoe UI",     size=sz(18), weight="bold")  # メッセージ
        self.font_correct   = ctk.CTkFont(family="Segoe UI",     size=sz(20))                 # 正解文（大）
        self.font_avg       = ctk.CTkFont(family="Segoe UI",     size=sz(20), weight="bold")  # AVG/正答率（大）
        self.font_score     = ctk.CTkFont(family="Segoe UI",     size=sz(20), weight="bold")  # SCORE（大）
        self.font_count     = ctk.CTkFont(family="Segoe UI",     size=sz(20), weight="bold")  # COUNT（大）
        self.font_button    = ctk.CTkFont(family="Segoe UI",     size=sz(18), weight="bold")
        self.font_section   = ctk.CTkFont(family="Yu Gothic UI", size=sz(16), weight="bold")
        self.font_hint      = ctk.CTkFont(family="Segoe UI",     size=sz(16))

        # ---- state ----
        self.sentences = SENTENCES
        self.sentence = ""
        self.words = []
        self.shuffled = []
        self.selected = []
        self.selected_indices = []  # UNDO用：押したタイルの番号を順番に記録
        self.used = set()
        self.correct_count = 0
        self.question_count = 0
        self.give_up_count = 0
        self.wrong_attempts = 0
        self.solve_times = []
        self.round_start_time = None
        self.total_time_limit = 15 * 60
        self.timer_running = False
        self.timer_job = None
        self.game_has_ended = False
        self.game_start_time = time.time()

        self.show_period = tk.IntVar(value=1)  # 1=表示, 0=非表示

        # FLASH RETENTION用
        self.flash_mode = tk.BooleanVar(value=False)
        self.flash_timer_job = None

        # 4モード選択用 ("normal" / "flash" / "listen" / "sparta")
        self.play_mode = ctk.StringVar(value="normal")
        self.current_round_mode = "normal"  # SPARTA中に実際に引くモード
        self.sparta_bag = []
        self.sparta_last_mode = None
        self.sparta_streak = 0
        self.mode_buttons = {}




        # strike合算
        self.strike_count = 0

        # ★ここから追加・更新
        self.sentence_tags = SENTENCE_TAGS          # 手順1で受け取ったタグリスト
        self.current_tags = []                     # 今出題されている文のタグ
        self.current_sentence_index = None         # 出題中の文の番号

        # 語数
        self.word_counts = [len(s.split()) for s in self.sentences]

        # ★文法タグのユニーク一覧（自動抽出）と選択変数
        all_unique = sorted(list({t for sublist in self.sentence_tags for t in sublist}))
        self.available_tags = ["ALL"] + all_unique
        self.grammar_var = ctk.StringVar(value="ALL")
        self.last_grammar = "ALL"
        # ★ここまで

       

        # 出題順管理
        
        self.last_candidates = None
        self.last_level = None

        self.last_seed = None
        self.current_seed = None
        self.order = []
        self.order_pos = 0

        # BGM ON/OFF
        self.bgm_on = ctk.StringVar(value="off")

        # 出題モード & 難易度
        self.mode_var = ctk.StringVar(value="random")     # "same"/"random"
        self.level_var = ctk.StringVar(value="random")    # "beginner"/"intermediate"/"normal"/"advanced"
        self.level_var.trace_add("write", self.on_level_changed)

        # ---- time-limit state (new_game で使うので先に作る) ----
        self.game_minutes = tk.IntVar(master=self, value=10)  # 既定15分
        self.time_rbs = []
        self.time_left = self.game_minutes.get() * 60
        self.timer_job = None






        # scoring
        self.score = 0
        self.last_gain = 0

        self._build_ui()

        # ★変更：いきなりゲームを開始せず、待機（設定可能）状態で立ち上げる
        self.game_has_ended = True
        self._set_time_controls_enabled(True)
        
        
        


       
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.update_progress_ui()  # ← 【ここに追加！】起動時の初期表示を最新にする

        self.update_highscore_ui()

        # __init__ の最後あたりで
        self.configure(cursor="arrow")

        # スリープ・最小化復帰対策
        self.bind("<FocusIn>", self.reset_audio)

        # どこで右クリックしても命綱を発動する
        self.bind_all("<Button-3>", self.use_lifeline)    


        # 命綱の3連符メロディ（半音指定：後からここを変えるだけ）
        # 0=ド, 2=レ, 4=ミ, 5=ファ, 7=ソ, 9=ラ, 11=シ, 12=高いド
        self.lifeline_melody = [0,9,12]
        self.lifeline_step_ms = 100  # 1音ごとの間隔（ミリ秒）
        self._lifeline_sound_cache = {}




# ▼▼▼ 緊急診断プリント ▼▼▼
        print("\n" + "=" * 50)
        print("【緊急診断：なぜ 295 なのか？】")
        print(f"1. ACTIVE_FILE のパス: {ACTIVE_FILE}")
        if os.path.exists(ACTIVE_FILE):
            with open(ACTIVE_FILE, "r", encoding="utf-8") as f:
                raw_lines = [l for l in f if l.strip()]
            print(f"2. active.txt の実際の行数: {len(raw_lines)} 行")
        else:
            print("2. active.txt が存在しません！")

        print(f"3. self.sentences に入っている総数: {len(self.sentences)} 件")

        # もし 299件 なのに 295件 に減っているなら、何が除外されているかを調査
        if hasattr(self, "get_filtered_candidates"):
            cand = self.get_filtered_candidates()
            print(f"4. get_filtered_candidates() の結果: {len(cand)} 件")

        print("=" * 50 + "\n")
        # ▲▲▲ ここまで ▲▲▲



    def _build_lifeline_sound(self):
        """命綱発動用の短い2音（時間回復っぽい上昇音）を生成"""
        try:
            sample_rate = 44100
            tones = [
                (880, 0.055),   # 1音目: 高めのラ (55ms)
                (1175, 0.075),  # 2音目: さらに高いレ (75ms)
            ]
            frames = bytearray()
            for freq, duration in tones:
                n_samples = int(sample_rate * duration)
                for i in range(n_samples):
                    t = i / sample_rate
                    # クリックノイズを防ぐため末尾をフェードアウト
                    env = max(0.0, 1.0 - (i / n_samples) ** 1.5)
                    sample = math.sin(2.0 * math.pi * freq * t) * 0.25 * env
                    frames.extend(struct.pack("<h", int(sample * 32767)))

            buf = io.BytesIO()
            with wave.open(buf, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(sample_rate)
                wf.writeframes(bytes(frames))
            buf.seek(0)
            return pygame.mixer.Sound(file=buf)
        except Exception:
            return None







    def speak_sentence(self, text: str = None):
        """指定された英文（未指定なら現在の問題文）をGoogle TTSで非同期再生（ハッシュキャッシュ対応）"""
        target_text = text if text else getattr(self, "sentence", "")
        if not target_text:
            return

        # 別スレッドで再生処理を実行（GUIのフリーズ防止）
        threading.Thread(
            target=self._play_tts_worker, args=(target_text,), daemon=True
        ).start()


    def on_listen_button(self):
        if getattr(self, "listen_btn_used", False):
            return
        self.listen_btn_used = True
        self.speaker_btn.configure(state="disabled", fg_color="#AFAFAF")
        self.speak_sentence()


    def get_audio_filepath(self, clean_text: str) -> str:
        """整形済みテキストから12桁ハッシュIDとパスを取得"""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        audio_dir = os.path.join(base_dir, "audio_cache")
        os.makedirs(audio_dir, exist_ok=True)

        # ここで「実際にどこを探しているか」を絶対パスで表示
        print(f"[DEBUG PATH] スクリプト基準の保存先: {audio_dir}")
        print(f"[DEBUG PATH] 現在の作業ディレクトリ(getcwd): {os.getcwd()}")

        # 事前生成スクリプトと全く同じ方法でハッシュ化
        hash_id = hashlib.md5(clean_text.encode('utf-8')).hexdigest()[:12]
        return os.path.join(audio_dir, f"{hash_id}.mp3")


    def _play_tts_worker(self, text: str):
        """別スレッドで動作する音声再生ワーカー"""
        try:
            # 余計な加工はせず、事前生成スクリプトと同じようにトリムのみ行う
            clean_text = text.strip()

            # 綺麗なテキストでハッシュを取得
            audio_file = self.get_audio_filepath(clean_text)

            print(f"[DEBUG] 変換前: {repr(text)}")
            print(f"[DEBUG] 変換後: {repr(clean_text)}")
            print(f"[DEBUG] 探しているファイル: {audio_file}")
            print(f"[DEBUG] ファイルの有無: {os.path.exists(audio_file)}")

            # キャッシュ判定と再生
            if not os.path.exists(audio_file):
                print(f"[gTTS] キャッシュ未発見のため新規生成中: {clean_text}")
                tts = gTTS(text=clean_text, lang="en")
                tts.save(audio_file)
            else:
                print(f"[CACHE] ★キャッシュ成功★ 読み込み中: {os.path.basename(audio_file)}")

            if not pygame.mixer.get_init():
                pygame.mixer.init()

            pygame.mixer.music.load(audio_file)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                time.sleep(0.1)

            pygame.mixer.music.unload()

        except Exception as e:
            print(f"TTS Error: {e}")
    

# ---------- audio reset (sleep / focus restore) ----------
    def reset_audio(self, event=None):
        try:
            # いったん完全停止
            try:
                pygame.mixer.music.stop()
            except:
                pass

            pygame.mixer.quit()
            pygame.mixer.init(buffer=4096)
            pygame.mixer.set_num_channels(32)

            # BGM が ON なら再開
            if self.bgm_on.get() == "on" and not self.game_has_ended:
                self.play_bgm(restart=True)

        except Exception as e:
            print("[AUDIO] reset error:", e)





    # ---------- BGM helper ----------
    def play_bgm(self, restart=False):
        if getattr(self, "game_has_ended", False):
            return
        if self.bgm_on.get() != "on" or not bgm_files:
            return
        try:
            if pygame.mixer.music.get_busy():
                if restart:
                    pygame.mixer.music.stop()
                else:
                    return
            track = random.choice(bgm_files)
            pygame.mixer.music.load(track)
            pygame.mixer.music.set_volume(0.2)
            pygame.mixer.music.play(-1)
        except pygame.error as e:
            print(f"[BGM] play error: {e}")

    def stop_bgm(self):
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            pass

    def on_bgm_toggle(self):
        if getattr(self, "game_has_ended", False):
            self.stop_bgm()
            return
        if self.bgm_on.get() == "on":
            self.play_bgm(restart=True)
        else:
            self.stop_bgm()





    
    # ---------- 難易度フィルタ ----------
    def _candidate_indices_by_level(self):
        level = self.level_var.get()

        if level == "easy":
            return [i for i, wc in enumerate(self.word_counts) 
                    if self.sentences[i] is not None and wc <= EASY_MAX]

        elif level == "beginner":
            return [i for i, wc in enumerate(self.word_counts) 
                    if self.sentences[i] is not None and wc <= BEGINNER_MAX]

        elif level == "high_beginner":
            return [i for i, wc in enumerate(self.word_counts) 
                    if self.sentences[i] is not None and HIGH_BEGINNER_MIN <= wc <= HIGH_BEGINNER_MAX]

        elif level == "intermediate":
            return [i for i, wc in enumerate(self.word_counts) 
                    if self.sentences[i] is not None and INTERMEDIATE_MIN <= wc <= INTERMEDIATE_MAX]

        elif level == "advanced":
            return [i for i, wc in enumerate(self.word_counts) 
                    if self.sentences[i] is not None and ADVANCED_MIN <= wc <= ADVANCED_MAX]

        else:
            return [i for i, s in enumerate(self.sentences) if s is not None]


    def on_level_changed(self, *args):
        # 難易度ラジオボタンが切り替わった瞬間にプルダウン横の件数を更新
        candidates = self.get_filtered_candidates()
        if hasattr(self, 'grammar_count_label'):
            self.grammar_count_label.configure(text=f"({len(candidates)})")

        self.update_highscore_ui()

        self._update_round_timer_visibility()  # ← 追加
        self._update_lifeline_ui()             # ← ついでに命綱ボタンも同期する場合



    # ── ★ここから追加：文法タグ抽出・同期ロジック ──
    def _candidate_indices_by_grammar(self):
        """文法タグにマッチするインデックスリストを返す"""
        selected_tag = self.grammar_var.get() if hasattr(self, 'grammar_var') else "ALL"
        if selected_tag == "ALL":
            # ★修正：None（卒業済み）ではない文だけを数える
            return [i for i, s in enumerate(self.sentences) if s is not None]
        
        # ★修正：None（卒業済み）ではなく、かつタグが一致する文だけを数える
        return [i for i, tags in enumerate(self.sentence_tags) 
                if self.sentences[i] is not None and selected_tag in tags]


    def get_filtered_candidates(self):
        """難易度(語数) × 文法タグの厳密なAND抽出"""
        level_candidates = set(self._candidate_indices_by_level())
        grammar_candidates = set(self._candidate_indices_by_grammar())

        # 語数レベルと文法タグの両方を満たすものだけを返す
        return list(level_candidates & grammar_candidates)




    
    def refresh_grammar_state(self):
        """文の増減に合わせてプルダウン選択肢とカウントを最新化"""
        remaining_tags = sorted(list({t for sublist in self.sentence_tags for t in sublist}))
        new_values = ["ALL"] + remaining_tags

        if hasattr(self, 'grammar_menu'):
            self.grammar_menu.configure(values=new_values)

        current_selection = self.grammar_var.get()
        if current_selection != "ALL" and current_selection not in remaining_tags:
            self.grammar_var.set("ALL")

        candidates = self.get_filtered_candidates()
        if hasattr(self, 'grammar_count_label'):
            self.grammar_count_label.configure(text=f"({len(candidates)})")

    def on_grammar_changed(self, choice):
        """プルダウン切り替え時のイベントハンドラ"""
        candidates = self.get_filtered_candidates()
        if hasattr(self, 'grammar_count_label'):
            self.grammar_count_label.configure(text=f"({len(candidates)})")
       




    # ---------- scoring helpers ----------
    def _time_bonus(self, dur):
        if dur <= 2:  return 24
        if dur <= 3:  return 21
        if dur <= 4:  return 18
        if dur <= 5:  return 15
        if dur <= 6:  return 12
        if dur <= 7:  return 10
        if dur <= 8:  return 9
        if dur <= 9:  return 8
        if dur <= 10: return 7
        if dur <= 15: return 6
        if dur <= 20: return 5
        if dur <= 25: return 4
        if dur <= 30: return 3
        if dur <= 35: return 2
        if dur <= 40: return 1

        return 0   # 30秒超を含め、それ以降は0
    

    def _base_points_on_success(self, wrongs):
        return 5 if wrongs == 0 else 3 if wrongs == 1 else 1

    def _update_score_ui(self):
        sign = "+" if self.last_gain >= 0 else ""
        self.score_label.configure(text=f"     SCORE: {self.score} ({sign}{self.last_gain} pts)")
        self.strike_label.configure(text=f"COUNT: {self.strike_count}/3")



    def _length_multiplier(self, word_count: int) -> float:
     
        if word_count <= 2:
            return 0.50
        if word_count <= 3:
            return 0.60
        if word_count <= 4:
            return 0.80
        if word_count <= 5:
            return 1.00
        if word_count <= 7:
            return 1.20
        if word_count <= 9:
            return 1.50
        if word_count <= 11:
            return 1.90
        if word_count <= 13:
            return 2.40
        if word_count <= 14:
            return 3.00
        if word_count <= 15:
            return 3.70
        if word_count <= 16:
            return 4.50
        if word_count <= 17:
            return 5.40
        if word_count <= 18:
            return 6.40
        if word_count <= 19:
            return 7.50
        if word_count <= 20:
            return 8.70
        return 8.70


    # ---------- UI ----------
    def _build_ui(self):

# Header
        top = ctk.CTkFrame(self, corner_radius=0, fg_color="#7DD6E0")
        top.pack(fill="x")

        # 1. 左側：タイトル
        ctk.CTkLabel(top, text="",
                     font=self.font_title).pack(side="left", padx=16, pady=12)



        # ── ★ここから追加：上部中央の文法選択プルダウン ──

# ── 上部中央の文法選択プルダウン（青信号カラー・縁つき） ──
        grammar_border = ctk.CTkFrame(
            top,
            fg_color="#00B894",       # 本体の色と揃えて角丸の隙間を埋める
            border_width=2,
            border_color="#00695C",   # 深い青緑（縁）
            corner_radius=8,
        )
        grammar_border.pack(side="left", padx=(0, 8), pady=12)

        self.grammar_menu = ctk.CTkOptionMenu(
            grammar_border,
            values=self.available_tags,
            variable=self.grammar_var,
            command=self.on_grammar_changed,
            width=210,
            height=34,
            font=self.font_button,
            dropdown_font=self.font_hint,
            fg_color="#B8D8C6",       # メインカラー：明るい青緑（信号機の青寄り）
            button_color="#27C7C2",   # 右端の▼ボタン部分：少し濃い青緑
            button_hover_color="#89B09A",  # ▼ボタンのホバー時
            text_color="#0A0A0A",
            corner_radius=6,          # 外枠(8)より少し小さくすると綺麗に収まる
        )
        self.grammar_menu.pack(padx=2, pady=2)

 
 
        # プルダウン横のリアルタイム件数表示（例: (3650)）
        self.grammar_count_label = ctk.CTkLabel(
            top,
            text=f"({len(self.sentences)})",
            font=self.font_hint,
            text_color="#2E2E2E"
        )
        self.grammar_count_label.pack(side="left", padx=(0, 16), pady=12)
        # ── ★ここまで追加 ──


# （既存の）グラマーリストのボタン
        # grammar_btn.pack(side="left", padx=(0, 10))

        # そのすぐ横に時計を置く
        self.round_timer_label = ctk.CTkLabel(
            top,  # ← グラマーリストボタンと同じ親フレームにする
            text="⏱ --",
            font=ctk.CTkFont(size=38, weight="bold"),
            text_color="#95A5A6",
            width=100,
            anchor="center",
        )
        self.round_timer_label.pack(side="left", padx=(5, 0))


# 命綱ボタン（残り3回・+5秒）
        self.lifeline_btn = ctk.CTkButton(
            top,  # ← 親フレームを指定（btnsの行に置くなら btns に変更）
            text="+5s (3)",
            font=ctk.CTkFont(size=18, weight="bold"),
            width=30,
            height=50,
            border_width=2,
            border_color="#323732",  # 濃いグリーン（テーマの緑を引き締める色）
            corner_radius=30,
                    
            fg_color="#61F49E",
            text_color="#404940",
            hover_color="#1AB259",
            command=self.use_lifeline,
        )
        
        self.lifeline_tooltip = ToolTip(
            self.lifeline_btn,
            "Right-click anywhere to extend time",
        )

       





        # 2. 右端：タイマー表示（最初に pack して一番右に寄せる）
        self.timer_label = ctk.CTkLabel(top, textvariable=self.timer_text, font=self.font_timer)
        self.timer_label.pack(side="right", padx=(8, 16))
        self.timer_default_color = self.timer_label.cget("text_color") or None



        



        # 3. 4モード選択ボタン（右寄せで pack するので逆順に並べる）
        mode_defs = [
            ("sparta", "SPARTA"),
            ("listen", "LISTEN"),
            ("flash",  "FLASH"),
            ("normal", "NORMAL"),
        ]
        for key, label in mode_defs:
            btn = ctk.CTkButton(
                top,
                text=label,
                width=105,
                height=36,
                corner_radius=10,
                font=self.font_button,
                command=lambda m=key: self.select_mode(m),
            )
            btn.pack(side="right", padx=(0, 8), pady=12)
            self.mode_buttons[key] = btn

        # 初期表示の色を反映（起動時は NORMAL がオレンジ）
        self._update_mode_buttons()
       






       
        # Body
        body = ctk.CTkFrame(self, fg_color=BG)
        body.pack(fill="both", expand=True, padx=PAD, pady=PAD)

        # Left panel (game area)
        left = ctk.CTkFrame(body, fg_color=CARD, corner_radius=RADIUS)
        left.pack(side="left", fill="both", expand=True, padx=(0, PAD))

       

        # ── ヘッダー用フレーム（横並びにするための透明な枠） ──
        header_row = ctk.CTkFrame(left, fg_color="transparent")
        header_row.pack(fill="x", padx=18, pady=(0, 6))

        # 左側：問題指示ラベル
        self.question_label = ctk.CTkLabel(
            header_row, text="", font=self.font_q_small, text_color="#2E2E2E"
        )
        self.question_label.pack(side="left")

        # 右側：プログレス表示用ラベル
        self.progress_label = ctk.CTkLabel(
            header_row,
            text="[Novice] Rank 1  |  Remaining: ---  |  Acquired: 0",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#0B74B0",
        )
        self.progress_label.pack(side="right")


        # ← 空行（1行分のスペーサー）
        ctk.CTkLabel(left, text="", height=40).pack()

        
        self.result_label = ctk.CTkLabel(
            left,
            text="HERE IS YOUR CHALLENGE",
            font=self.font_result,
            text_color="#2E2E2E",
            wraplength=1000,     # ← 横幅(px)。ウィンドウ幅に合わせて調整
            justify="left"       # left / center / right
        )

        self.result_label.pack(fill="x", padx=18, pady=(0, 8))

        # Word pool
        self.pool = ctk.CTkFrame(left, fg_color=CARD)
        self.pool.pack(fill="x", padx=18, pady=(4, 4))

      
      
      
      
      
       # Buttons row (Shuffle / Clear / Undo / Listen ... Answer)
        btns = ctk.CTkFrame(left, fg_color=CARD)
        btns.pack(fill="x", padx=18, pady=(10, 18))




       

       # 左側：SHUFFLE / CLEAR / UNDO（小さめに揃える）
        sub_btn_style = dict(
            font=self.font_button,
            width=110,
            height=50,
            border_width=2,
            border_color="#1E8449",  # 濃いグリーン（テーマの緑を引き締める色）
            corner_radius=10,
        )



        
        ctk.CTkButton(btns, text="SHUFFLE", command=self.shuffle_words, **sub_btn_style).pack(side="left", padx=(0, 6))
        ctk.CTkButton(btns, text="CLEAR",   command=self.clear_answer,  **sub_btn_style).pack(side="left", padx=(0, 6))
        ctk.CTkButton(btns, text="UNDO",    command=self.undo_word,     **sub_btn_style).pack(side="left", padx=(0, 6))
        
        



# 右側まとめ用：LISTEN と ANSWER を中央寄りに置く透明な枠
        action_wrap = ctk.CTkFrame(btns, fg_color="transparent")
        action_wrap.pack(side="right", padx=(0, 100))  # ← 10 を大きくするほど中央に寄る

        # 音声再生ボタン（縁＋角丸つき）
        self.speaker_btn = ctk.CTkButton(
            action_wrap,
            text="🔊 LISTEN",
            font=self.font_button,
            width=110,
            height=50,
            corner_radius=10,
            fg_color="#E57D27",
            hover_color="#D0A030",
            border_width=2,
            border_color="#A04000",
            command=self.on_listen_button,
        )
        self.speaker_btn.pack(side="left", padx=(0, 40))  # ← 40 は LISTEN と ANSWER の間隔

        # 右端：ANSWER ボタン（縁＋角丸つき）
        self.answer_btn = ctk.CTkButton(
            action_wrap,
            text="ANSWER",
            font=self.font_button,
            width=150,
            height=62,
            corner_radius=10,
            fg_color="#27C7C2",
            hover_color="#1A928A",
            border_width=3,
            border_color="#1B4F72",
            command=self.check_answer,
        )
        self.answer_btn.pack(side="left")


        



        # Status
        self.message_label = ctk.CTkLabel(left, text="", text_color="#C0392B", font=self.font_status)
        self.message_label.pack(anchor="w", padx=18, pady=(0, 4))
        self.correct_sentence_label = ctk.CTkLabel(left, text="", text_color="#1B7A33", font=self.font_correct)
        self.correct_sentence_label.pack(anchor="w", padx=18, pady=(0, 2))


# スコアと失敗カウントを横並びにするための透明な枠
        score_row = ctk.CTkFrame(left, fg_color="transparent")
        score_row.pack(fill="x", padx=18, pady=(0, 10))

        # 正答率＆平均
        self.avg_time_label = ctk.CTkLabel(
            score_row, text="CORRECT: 0/0 | AVG: 0.0 sec | 0%", text_color="#1C5C86", font=self.font_avg
        )
        self.avg_time_label.pack(side="left")

        # 左側：スコア表示（合計と直近得点）
        self.score_label = ctk.CTkLabel(
            score_row, text="     SCORE: 0 (+0 pts)", text_color="#2C3E50", font=self.font_score
        )
        self.score_label.pack(side="left")

        # 右側：失敗カウント表示
        self.strike_label = ctk.CTkLabel(
            score_row, text="   COUNT: 0/3", text_color="#0F568B", font=self.font_count
        )
        self.strike_label.pack(side="right")



        


        

    # ハイスコア表示
        self.highscore_label = ctk.CTkLabel(
            left, text="BEST: ---", text_color="#0F568B", font=self.font_status
        )
        

# 左画面のいちばん下に固定する
        self.highscore_label.pack(side="bottom", anchor="w", padx=18, pady=(0, 14))

        self.praise_label = ctk.CTkLabel(
        left, text="", text_color="#1B7A33", font=self.font_status
        )
        self.praise_label.pack(anchor="w", padx=18, pady=(0, 8))

        

# Right panel (controls)
        right = ctk.CTkFrame(body, fg_color=CARD, corner_radius=RADIUS, width=320)
        right.pack(side="right", fill="y")

        # --- TIME LIMIT ---
        ctk.CTkLabel(right, text="TIME LIMIT", font=self.font_section).pack(anchor="w", padx=16, pady=(12, 4))

        time_wrap = ctk.CTkFrame(right, fg_color=CARD)
        time_wrap.pack(anchor="w", padx=16, pady=(0, 10))

        values = [(5, "5 min"), (10, "10 min"), (15, "15 min"), (20, "20 min")]
        for i, (val, text) in enumerate(values):
            r, c = divmod(i, 2)
            rb = ctk.CTkRadioButton(
                time_wrap,
                text=text,
                variable=self.game_minutes,
                value=val,
                command=self._on_time_changed
            )
            rb.grid(row=r, column=c, padx=(0, 16), pady=4, sticky="w")
            self.time_rbs.append(rb)

        time_wrap.grid_columnconfigure(0, weight=1)
        time_wrap.grid_columnconfigure(1, weight=1)

        # --- CAPITAL LETTER HINT ---
        ctk.CTkLabel(right, text="CAPITAL LETTER HINT", font=self.font_section).pack(anchor="w", padx=16, pady=(12, 4))

        self.setting_frame = ctk.CTkFrame(right, fg_color=CARD)
        self.setting_frame.pack(anchor="w", padx=16, pady=(0, 10))

        ctk.CTkRadioButton(
            self.setting_frame,
            text="ON",
            variable=self.challenge_mode,
            value=0
        ).pack(side="left", padx=(0, 16), pady=2)

        ctk.CTkRadioButton(
            self.setting_frame,
            text="OFF",
            variable=self.challenge_mode,
            value=1
        ).pack(side="left", padx=0, pady=2)

        # --- PERIOD(.) HINT ---
        ctk.CTkLabel(right, text="PERIOD(.)HINT", font=self.font_section).pack(anchor="w", padx=16, pady=(12, 4))

        period_frame = ctk.CTkFrame(right, fg_color=CARD)
        period_frame.pack(anchor="w", padx=16, pady=(0, 10))

        ctk.CTkRadioButton(
            period_frame,
            text="SHOW",
            variable=self.show_period,
            value=1
        ).pack(side="left", padx=(0, 16))

        ctk.CTkRadioButton(
            period_frame,
            text="HIDE",
            variable=self.show_period,
            value=0
        ).pack(side="left", padx=0)

        # --- QUESTION STYLE ---
        ctk.CTkLabel(right, text="QUESTION STYLE", font=self.font_section).pack(anchor="w", padx=16, pady=(16, 6))
        style_row = ctk.CTkFrame(right, fg_color=CARD)
        style_row.pack(anchor="w", padx=16, pady=(0, 10))
        ctk.CTkRadioButton(style_row, text="SAME SEQUENCE",   variable=self.mode_var, value="same").pack(anchor="w", pady=(0, 8))
        ctk.CTkRadioButton(style_row, text="RANDOM SEQUENCE", variable=self.mode_var, value="random").pack(anchor="w")

        # --- BGM ---
        ctk.CTkLabel(right, text="MUSIC", font=self.font_section).pack(anchor="w", padx=16, pady=(12, 4))
        bgm_row = ctk.CTkFrame(right, fg_color=CARD)
        bgm_row.pack(anchor="w", padx=16, pady=(0, 10))
        ctk.CTkRadioButton(bgm_row, text="ON",  variable=self.bgm_on, value="on",
                           command=self.on_bgm_toggle).pack(side="left", padx=(0, 16))
        ctk.CTkRadioButton(bgm_row, text="OFF", variable=self.bgm_on, value="off",
                           command=self.on_bgm_toggle).pack(side="left", padx=0)

        # --- LEVEL ---
        ctk.CTkLabel(right, text="LEVEL", font=self.font_section).pack(anchor="w", padx=16, pady=(12, 4))
        level_wrap = ctk.CTkFrame(right, fg_color=CARD)
        level_wrap.pack(anchor="w", padx=16, pady=(0, 10), fill="x")

        level_items = [
            ("Easy",          "easy",          0, 0),
            ("High_Beginner", "high_beginner", 0, 1),
            ("Beginner",      "beginner",      1, 0),
            ("Intermediate",  "intermediate",  1, 1),
            ("Random",        "random",        2, 0),
            ("Advanced",      "advanced",      2, 1),
        ]
        for text, val, r, c in level_items:
            ctk.CTkRadioButton(
                level_wrap, text=text, variable=self.level_var, value=val
            ).grid(row=r, column=c, padx=(0, 16), pady=4, sticky="w")


        
        ctrl = ctk.CTkFrame(right, fg_color=CARD)
        ctrl.pack(fill="x", padx=12, pady=(20, 10))

       # ★ self.giveup_btn に代入
        self.giveup_btn = ctk.CTkButton(
            ctrl,
            text="GIVE UP",
            font=self.font_button,
            border_width=2,
            border_color="#1E8449",
            corner_radius=10,
            command=self.give_up,
        )
        self.giveup_btn.pack(fill="x", pady=(0, 8))

        # NEW GAME ボタンはそのまま
        ctk.CTkButton(
            ctrl,
            text="NEW GAME",
            font=self.font_button,
            border_width=2,
            border_color="#1E8449",
            corner_radius=10,
            command=self.new_game,
        ).pack(fill="x")

        self._update_lifeline_ui()

        self._update_round_timer_visibility()
        self._update_lifeline_ui()      















    # ---------- ゲームロジック ----------
    def _build_pool(self):


        mode = self._active_mode()
        is_flash = (mode == "flash")
        is_listen = (mode == "listen")
       

        # 2. ★チラつき防止：タイルの生成やテキスト更新が入る前に、即座に READY 表示にする
        if is_flash or is_listen:
            if hasattr(self, 'result_label'):
                self.result_label.configure(
                    text="READY... 3", 
                    text_color="#E67E22"
                )



# ----------------------------------------------------
        # (既存のタイル生成・配置処理: button の destroy や grid 配置など)
        for w in self.pool.winfo_children():
            w.destroy()
        cols = 4
        self.pool_buttons = []
        for i, w in enumerate(self.shuffled):
            b = ctk.CTkButton(
                self.pool,
                text=w,
                width=160,
                height=48,
                font=self.tile_font,
                corner_radius=RADIUS,
                fg_color="white",
                text_color=TEXT,
                hover_color="#EAF7EF",
                border_width=2,
                border_color="#7E807F",  # 落ち着いたグリーン（待機中モードボタンと同系色）
                command=lambda ww=w, idx=i: self.on_word_click(ww, idx),
            )
            r, c = divmod(i, cols)
            b.grid(row=r, column=c, padx=8, pady=8, sticky="ew")
            self.pool_buttons.append(b)
        for c in range(cols):
            self.pool.grid_columnconfigure(c, weight=1)





       
        # ----------------------------------------------------

        # 3. タイマー開始または通常表示の呼び出し
        if is_flash or is_listen:
            self.start_flash_timer()
        else:
            self.cancel_flash_timer()
            self.is_tile_locked = False
            self.set_tiles_enabled_style()
            self._update_result()

# ★ ここを追加！ 通常モード時は問題表示完了と同時に計測をスタートする
            import time
            self.round_start_time = time.perf_counter()

            self.start_round_timer()

       
    def on_word_click(self, word, idx):

# --- 追加：タイマー表示中（ロック中）はクリックを無視する ---
        if getattr(self, 'is_tile_locked', False):
            return

        if idx in self.used:
            return
        self.used.add(idx)
        self.selected.append(word)
        self.selected_indices.append(idx)
        self.pool_buttons[idx].configure(state="disabled", fg_color="#AFAFAF")
        self._update_result()

    
    def _update_result(self):
        # モード状態およびフェーズの取得
        
        mode = self._active_mode()
        is_flash_on = (mode == "flash")
        is_listen_on = (mode == "listen")

        is_ready = getattr(self, 'is_tile_locked', False) and getattr(self, 'flash_step', '') == "READY"

        # 1. プレイヤーが単語タイルを1つでも選択している場合
        if self.selected:
            words_per_line = 10
            lines = [
                " ".join(self.selected[i:i+words_per_line])
                for i in range(0, len(self.selected), words_per_line)
            ]
            text = "\n".join(lines)
            color = "#2E2E2E"
            if hasattr(self, 'result_label'):
                self.result_label.configure(text=text, text_color=color)

        # 2. まだタイルを一度も選択していない場合
        else:
            # READY カウントダウン中は READY... 表示を崩さず維持
            if is_ready:
                pass
            elif is_listen_on:
                text = "[ LISTEN & RECONSTRUCT! ]"
                color = "#2980B9"
                if hasattr(self, 'result_label'):
                    self.result_label.configure(text=text, text_color=color)
            elif is_flash_on:
                if getattr(self, 'flash_step', '') == "SHOW":
                    # お手本表示フェーズ（英文記憶タイム）
                    display_words = getattr(self, 'words', [])
                    words_per_line = 10
                    lines = [
                        " ".join(display_words[i:i+words_per_line])
                        for i in range(0, len(display_words), words_per_line)
                    ]
                    text = "\n".join(lines) if lines else "HERE IS YOUR CHALLENGE"
                    color = "#2E2E2E"
                else:
                    # 伏字フェーズ
                    text = "[ MEMORIZE & RECONSTRUCT! ]"
                    color = "#C0392B"
                if hasattr(self, 'result_label'):
                    self.result_label.configure(text=text, text_color=color)
            else:
                # 通常モード（FLASH / LISTEN ともに OFF）
                text = "HERE IS YOUR CHALLENGE"
                color = "#2E2E2E"
                if hasattr(self, 'result_label'):
                    self.result_label.configure(text=text, text_color=color)

        # 3. アベレージタイム・スコアの更新（ここを常に実行）
        if hasattr(self, 'avg_time_label'):
            pct = (self.correct_count / self.question_count * 100) if self.question_count else 0.0
            self.avg_time_label.configure(
                text=f"CORRECT: {self.correct_count}/{self.question_count} | AVG: {self._avg_time():.1f} sec | {pct:.0f}%"
            )
   

        def toggle_flash_mode(self):
        # FLASH OFF に切り替わった場合のみ実行する
         if not self.flash_mode.get():
            # 残っているフラッシュタイマーがあれば停止・消去
            if hasattr(self, 'flash_timer_job') and self.flash_timer_job is not None:
                self.after_cancel(self.flash_timer_job)
                self.flash_timer_job = None

            # カウントダウンタイマーも残っていれば停止・消去
            if hasattr(self, 'cd_timer_job') and self.cd_timer_job is not None:
                self.after_cancel(self.cd_timer_job)
                self.cd_timer_job = None

            # 1. タイルの操作ロックを確実に解除（OFF時のみ）
            self.is_tile_locked = False

            # 2. タイマー基準時間を「今」にセット（OFF時のみ）
            self.round_start_time = time.perf_counter()

            # 選択状態をリセットし、画面を通常モード用に再描画
            self.restore_question_text()
            self._update_result()

         else:
            # FLASH ON に切り替わった場合は、次の問題からフラッシュを開始できるよう状態を整える
            self.start_flash_timer()
    

    def _avg_time(self):
        return (sum(self.solve_times) / len(self.solve_times)) if self.solve_times else 0.0

    def shuffle_words(self):
        """単語タイルのシャッフル（ロック中は無効）"""
        # 1. READYカウントダウン中やお探しの表示中（ロック時）はシャッフルを禁止
        if getattr(self, 'is_tile_locked', False):
            return

        # 2. 配列のシャッフルと選択状態のリセット
        random.shuffle(self.shuffled)
        if 'shufflesound' in globals() or hasattr(self, 'shufflesound'):
            try:
                shufflesound.play()
            except Exception:
                pass

        self.selected.clear()
        self.used.clear()
        self.selected_indices.clear()

        # 3. ★ _build_pool() を使わず、既存ボタンのテキスト更新と有効化を行う
        if hasattr(self, 'pool_buttons') and self.pool_buttons:
            for i, (btn, w) in enumerate(zip(self.pool_buttons, self.shuffled)):
                btn.configure(
                    text=w,
                    state="normal",
                    fg_color="white",
                    text_color=TEXT,
                    command=lambda ww=w, idx=i: self.on_word_click(ww, idx)
                )

        # ★ ここを追加：間違えてシャッフルされた時はお手本(SHOW)ではなく伏字(HIDE)にする
        if hasattr(self, 'flash_mode') and self.flash_mode.get():
            self.flash_step = "HIDE"    


        # 4. 表示とメッセージのリセット
        self._update_result()
        if hasattr(self, 'message_label'):
            self.message_label.configure(text="")


    def clear_answer(self):
        """CLEARボタン押下時の処理（タイマーを再起動せず選択のみリセット）"""
        # カウントダウン中（タイルロック時）は操作をスキップ
        if getattr(self, "is_tile_locked", False):
            return

        # 選択状態をリセット
        self.selected.clear()
        self.used.clear()
        self.selected_indices.clear()

        # メッセージ表示のクリア
        if hasattr(self, 'message_label'):
            self.message_label.configure(text="")

        mode = self._active_mode()
        is_flash = (mode == "flash")
        is_listen = (mode == "listen")

        if is_listen:
            if hasattr(self, 'result_label'):
                self.result_label.configure(
                    text="[ LISTEN & RECONSTRUCT! ]", 
                    text_color="#2980B9"
                )
        elif is_flash:
            if hasattr(self, 'result_label'):
                self.result_label.configure(
                    text="[ MEMORIZE & RECONSTRUCT! ]", 
                    text_color="#C0392B"
                )
        else:
            self._update_result()

        # タイルの表示状態（押せる状態）を再描画
        self.set_tiles_enabled_style()




    def undo_word(self):
        """直前に選んだ単語タイルを1つだけ取り消して戻す"""
        if getattr(self, "is_tile_locked", False):
            return
        if not self.selected or not self.selected_indices:
            return

        # 最後の選択を1つ取り出す
        self.selected.pop()
        last_idx = self.selected_indices.pop()
        self.used.discard(last_idx)

        # 対応するタイルボタンを再び押せる状態に戻す
        if hasattr(self, "pool_buttons") and 0 <= last_idx < len(self.pool_buttons):
            self.pool_buttons[last_idx].configure(
                state="normal",
                fg_color="white",
                text_color=TEXT,
            )

        # FLASHモードで0語まで戻したときにお手本が再表示されないようにする
        if not self.selected and self._active_mode() == "flash":
            self.flash_step = "HIDE"

        self._update_result()






    
    def _count_strike_and_next(self, reason_text=""):
        self.strike_count += 1
        if reason_text:
            self.message_label.configure(text=f"{reason_text} → COUNT {self.strike_count}/3", text_color="#C0392B")
        self._update_score_ui()
        if self.strike_count >= 3:
            self.end_game()
        else:
            self.reset_round()

    def _fail_current_round(self):
        self.last_gain = -15
        self.score += -15
        self.question_count += 1
        self.correct_sentence_label.configure(text=f"THE ANSWER IS\n{self.sentence}")
        self._update_score_ui()
        self._count_strike_and_next("MISS x2 → -15 pts")

    
    def get_sound_count(self,elapsed):
        if elapsed < 6.0:
            return 3      # かなり速い
        elif elapsed < 9.0:
            return 2      # 少し速い
        else:
            return 1      # 通常

    def play_correct_sound(self, count):
        for _ in range(count):
          correctsound.play()
          pygame.time.delay(100)

    def normalize_sentence(self, s: str) -> str:
        s = s.lower()
        
        return s


    def _get_answer_for_check(self):
        """
        正解判定用の文を返す
        """
        s = self.sentence

        if self.challenge_mode.get() == 1:  # NO HINTS / Challenge
            s = s.lower()
            
        return s




    def _apply_period_setting(self, sentence: str) -> str:
        s = sentence.rstrip()

        if self.show_period.get() == 0:
            # 非表示：文末の . を除去
            if s.endswith("."):
               s = s[:-1]
        else:
            # 表示：なければ付ける
            if not s.endswith("."):
                s += ""

        return s




    def play_acquired_rising(self, sound=None, steps=(2, 9, 14), interval_ms=220):
        base = sound if sound is not None else correctsound
        if base is None:
            return

        try:
            import numpy as np
            arr = pygame.sndarray.array(base)
            self._rising_sounds = []

            for i, st in enumerate(steps):
                rate = 2 ** (st / 12.0)
                idx = np.arange(0, len(arr), rate).astype(int)
                idx = idx[idx < len(arr)]
                sliced = np.ascontiguousarray(arr[idx])
                snd = pygame.sndarray.make_sound(sliced)
                snd.set_volume(base.get_volume())
                self._rising_sounds.append(snd)
                self.after(i * interval_ms, snd.play)
        except Exception as e:
            print(f"[SE] エラー: {type(e).__name__}: {e}")
            base.play()





    def check_answer(self):

        dur = 0.0  # ← 必須（UnboundLocalError防止）
        user = " ".join(self.selected)
        answer = self._get_answer_for_check()
        pass_status = ""  # ← これを追加しておく

        # ── 正解 ────────────────────────────────
        if norm(user) == norm(answer):

           
            # ★ None チェック ＆ time.time() に変更
            if self.round_start_time is not None:
                solve_time = max(0.0, time.perf_counter() - self.round_start_time)
            else:
                solve_time = 0.0

            dur = solve_time

            self.cancel_flash_timer()
            
           # 目標秒数を取得（単語数から計算）
            target_time = get_target_time(" ".join(self.words))

            # 目標秒数以内なら3回（ピッチ上昇）、過ぎていれば1回（通常）

            print(f"[CHECK] solve={solve_time:.2f}, target={target_time:.2f}")
            

            if solve_time <= target_time:
                self.play_acquired_rising(correctsound)
                # SPARTA時、速解きボーナス
                if self.play_mode.get() == "sparta":
                    if self.lifeline_left == 0:
                        # 残数0ならまず1回復活させる（+5sec (1)）
                        self.lifeline_left = 1
                        self._update_lifeline_ui()
                    elif self.lifeline_bonus < 10:
                        # 残数があるときは秒数を育てる（最大+8秒）
                        self.lifeline_bonus += 1
                        self._update_lifeline_ui()
            else:
                if correctsound is not None:
                    correctsound.play()


            
            
            self.correct_count += 1
            self.question_count += 1

            base = self._base_points_on_success(self.wrong_attempts)
            bonus = self._time_bonus(dur)

            wc = len(self.words)
            mult = self._length_multiplier(wc)

            raw = base + bonus
            gained = int(round(raw * mult))

            self.last_gain = gained
            self.score += gained

            self.message_label.configure(
                text=f"+{gained} pts  (base {base}, time +{bonus}, "
                     f"len {wc} ×{mult:.2f}, {dur:.1f}s, wrong {self.wrong_attempts})",
                text_color="#16A085"
            )



            # ▼▼▼【ここから追加：Progress Mode 卒業判定（タグ対応・動的同期版）】▼▼▼
            target_time = get_target_time(self.sentence)
            is_graduated = dur <= target_time

        


            if is_graduated:
                # 1. 保存用のタグ付きテキストを復元
                if hasattr(self, 'current_tags') and self.current_tags and self.current_tags != ["General"]:
                    tag_prefix = "[" + "|".join(self.current_tags) + "], "
                    full_line = tag_prefix + self.sentence
                else:
                    full_line = self.sentence

                # 2. acquired.txt に追記（タグ付きで保存）
                with open(ACQUIRED_FILE, "a", encoding="utf-8") as f:
                    f.write(full_line + "\n")

                # 3. active.txt から該当行を削除
                if os.path.exists(ACTIVE_FILE):
                    with open(ACTIVE_FILE, "r", encoding="utf-8") as f:
                        lines = [line.strip() for line in f if line.strip()]

                    target_idx = -1
                    for idx, l in enumerate(lines):
                        if l == full_line or l.endswith(self.sentence):
                            target_idx = idx
                            break

                    if target_idx != -1:
                        lines.pop(target_idx)
                        with open(ACTIVE_FILE, "w", encoding="utf-8") as f:
                            for s in lines:
                                f.write(s + "\n")

                # 席番号を詰めずに「卒業済（None）」にする
                if hasattr(self, 'current_sentence_index') and self.current_sentence_index is not None:
                    c_idx = self.current_sentence_index
                    if 0 <= c_idx < len(self.sentences):
                        self.sentences[c_idx] = None

                # プルダウン横の件数表示を更新
                candidates = self.get_filtered_candidates()
                if hasattr(self, 'grammar_count_label'):
                    self.grammar_count_label.configure(text=f"({len(candidates)})")
               

                # 4. 画面右上の進捗バー（残り数・獲得数・称号）を更新
                self.update_progress_ui()

                pass_status = f" [ACQUIRED! Target: {target_time:.1f}s]"
            else:
                pass_status = f" [Target: {target_time:.1f}s]"


                

               
            # ▲▲▲【ここまで修正】▲▲▲


            self.correct_sentence_label.configure(
                text_color="#1C5C86",  # 濃いネイビー（紺色）
                font=ctk.CTkFont(family="Segoe UI", size=22, weight="bold"),
                text=f"CORRECT!  Solve Time: {solve_time:.2f} sec\n\n{self.sentence}\n"
            )

            

            self.solve_times.append(dur)
            self.wrong_attempts = 0

            # ──【追加】全問クリア判定 ──
            # 残りの未クリア問題があるか確認
            remaining = self.get_filtered_candidates()
            if len(remaining) == 0:
                self.end_game(cleared=True)
                return  # ★ ここで完全に打ち切り！下の reset_round() には絶対に行かせない

            self.reset_round()  # （1417行目）
            
            self.restore_question_text()
            self._update_score_ui()
            self.update_progress_ui()  # ← 【ここに追加！】問題が1問減ったので、画面の数字を更新する


           

            

            
            

        # ── 不正解 ──────────────────────────────
        else:
            self.wrong_attempts += 1
            wrongsound.play()
            self.correct_sentence_label.configure(text="")

            if self.wrong_attempts >= 2:

                self.cancel_flash_timer()

                self._fail_current_round()
                self.message_label.configure(text="")
                giveupsound.play()
            else:
                self.shuffle_words()
                self.message_label.configure(
                    text=f"WRONG! TRY AGAIN ({self.wrong_attempts}/2)",
                    text_color="#C0392B"
                )
    
    
            

    def give_up(self):

            self.cancel_flash_timer()
            
            self.message_label.configure(text="", text_color="#5BE1BE")
            self.give_up_count += 1
            giveupsound.play()

            self.last_gain = -20
            self.score += -20
            self._update_score_ui()

            self.correct_sentence_label.configure(
        text=f"THE ANSWER IS\n{self.sentence}"
    )
            self.question_count += 1
            self._count_strike_and_next("GIVE UP → -20 pts")


    def _force_end_by_giveup(self):
         self.stop_timer()
         self.end_game()



    def new_game(self, first=False):
    # --- BGM/フラグ類 ---
        startsound.play()
        self.game_has_ended = False
        self.stop_bgm()
        self.play_bgm(restart=True)

        self.timer_label.configure(text_color=self.timer_default_color)
        self.praise_label.configure(text="")
                                    
    # --- ボタン/カウンタ初期化 ---
        self.answer_btn.configure(state="normal")
        self.giveup_btn.configure(state="normal")   # 再開時に有効化
        self.give_up_count = 0
        self.wrong_attempts = 0
        self.strike_count = 0
        self.reset_lifelines()

        self.correct_sentence_label.configure(text="")
        self.message_label.configure(text="")

        self.correct_count = 0
        self.question_count = 0
        self.solve_times.clear()
        self.score = 0
        self.last_gain = 0
        self._update_score_ui()

        self.avg_time_label.configure(text=f"CORRECT: 0/0 | AVG: 0.0 sec | 0%")





        current_level = self.level_var.get()
        # ★追加：現在の文法タグも取得
        current_grammar = self.grammar_var.get() if hasattr(self, 'grammar_var') else "ALL"

        # ★更新：レベルまたは文法タグが変わったら same sequence をリセット
        if current_level != self.last_level or getattr(self, 'last_grammar', None) != current_grammar:
            self.last_seed = None
            self.last_candidates = None

        self.last_level = current_level
        self.last_grammar = current_grammar

        # --- 出題候補の作成 ---
        # ★更新：語数レベル × 文法タグのAND抽出関数を呼び出す
        candidates = self.get_filtered_candidates()
        if not candidates:
            messagebox.showwarning("FILTER", "No sentence matches the filter. Resetting to ALL.")
            if hasattr(self, 'grammar_var'):
                self.grammar_var.set("ALL")
            candidates = list(range(len(self.sentences)))

        if self.mode_var.get() == "same" and (self.last_seed is not None):
            self.current_seed = self.last_seed
            
        else:
            self.current_seed = random.randrange(2**31)
            self.last_seed = self.current_seed
            self.last_candidates = candidates[:]   # ← 保存

        rng = random.Random(self.current_seed)
        self.order = candidates[:]
        rng.shuffle(self.order)
        self.order_pos = 0



       


    # --- 制限時間の適用（★ここが今回の肝） ---
        self._set_time_controls_enabled(False)                # ゲーム中は変更不可
        self.time_left = self.game_minutes.get() * 60         # ラジオ選択分
        self._update_timer_label(self.time_left)
        self.stop_timer()                                     # 念のため二重起動防止
        self.start_timer()                                    # カウントダウン開始

    # --- 1問目のセット ---
        self.reset_round()

        



    
    def reset_round(self):

 # ★追加：ゲーム終了フラグが立っているときは次のラウンドを作らない！
        if getattr(self, "game_has_ended", False):
            return
# ──【最優先】未クリア問題が 0 件ならゲーム終了して脱出 ──
        remaining = self.get_filtered_candidates()
        if len(remaining) == 0:
            self.cancel_flash_timer()  # タイマーを確実に止める
            self.end_game(cleared=True)
            return  # ★ ここで絶対に処理を打ち切る！
        
        self.message_label.configure(text="", text_color="#5BE1BE")
        self.selected.clear()
        self.used.clear()
        self.selected_indices.clear()

        if self.play_mode.get() == "sparta":
          self.current_round_mode = self._next_sparta_mode()
        else:
            self.current_round_mode = self.play_mode.get()

        self._pick_sentence()
        self.wrong_attempts = 0

        # LISTENボタンを毎ラウンド1回だけ押せる状態に戻す
        self.listen_btn_used = False
        if hasattr(self, "speaker_btn"):
            self.speaker_btn.configure(state="normal", fg_color="#E57D27")


        self.round_start_time = time.perf_counter()
    # 重いUI再構築は idle に回す
        self.after_idle(self._rebuild_round)

        # ▼▼ FLASH RETENTION タイマーの開始 ▼▼
        self.restore_question_text()
        self.start_flash_timer()




    def _rebuild_round(self):

# ★追加：ゲーム終了後は絶対にタイル生成も音声再生も行わない！
        if getattr(self, "game_has_ended", False):
            return
        self._build_pool()
        self._update_result()
# --------------------------------------------------
        # ★ 一番最後に追加：もし現在フラッシュでロック中なら、今出来上がったタイルをグレーにする！
        if getattr(self, 'is_tile_locked', False):
            self.set_tiles_disabled_style()
        # --------------------------------------------------




    def _make_challenge_sentence(self, sentence):
        s = sentence.lower()                  # 全部小文字
        
        return s

    
        

    

    def _pick_sentence(self):

# ★ ここを追加：現在のリストの残数を出力
        print(f"[DEBUG] 現在の order_pos: {self.order_pos} / 全体数: {len(self.order)}")

        # 有効な問題が見つかるまでリストを順に進める
        found = False
        while self.order_pos < len(self.order):
            idx = self.order[self.order_pos]
            self.order_pos += 1

            # リスト範囲内かつ、None（卒業済み）でなければ採用
            if 0 <= idx < len(self.sentences) and self.sentences[idx] is not None:
                found = True
                break

        # 4問すべて走査して、もう残りの有効な問題がない場合のみ全問クリア
        if not found:
            self.end_game(cleared=True)
            return


        # ★追加：出題中インデックスを記録
        self.current_sentence_index = idx
        self.sentence = self.sentences[idx]
        # ★追加：出題中の文のタグ一覧を保持
        self.current_tags = self.sentence_tags[idx] if hasattr(self, 'sentence_tags') and len(self.sentence_tags) > idx else []

        # ① まず表示用文を作る
        display_sentence = self.sentence

        # ② ピリオド設定を反映
        display_sentence = self._apply_period_setting(display_sentence)

        # ③ Challenge モードなら小文字化（表示用だけ）
        if self.challenge_mode.get() == 1:
            display_sentence = display_sentence.lower()

        # ④ 分解
        self.words = display_sentence.split()
        self.shuffled = self.words[:]
        random.shuffle(self.shuffled)

        mode = self._active_mode()
        if self.play_mode.get() == "sparta":
          badge = {"normal": "NORMAL", "flash": "FLASH", "listen": "LISTEN"}[mode]
          self.question_label.configure(text=f"SPARTA  [ {badge} ]")
        else:
          self.question_label.configure(text="MAKE CORRECT SENTENCES!")

        # ★【修正点】
        # FLASHモードの時は、出題時には round_start_time を記録しない（Noneまたはそのままにする）
        # ※通常モード時のみ、出題時の time.time() を記録する
        if not hasattr(self, 'flash_mode') or not self.flash_mode.get():
            self.round_start_time = time.time()  # perf_counter() ではなく time.time() に変更
        else:
            self.round_start_time = None  # FLASHモード時は伏字(hide_question_text)になった瞬間に記録するため

        
        # ▼【追加】出題直後は result_label に見本英文を表示
        if hasattr(self, 'result_label'):
            self.result_label.configure(text=display_sentence, text_color="#2E2E2E")






    def start_timer(self):
        """タイマー開始（New Game 時に呼ぶ）"""
        self.stop_timer()  # 二重起動防止
        self.timer_job = self.after(1000, self._tick)

    
    def _tick(self):
        """1秒ごとのカウントダウン処理"""
        if self._in_tick:
            # 何かの理由で再入しそうになったらスキップ
            self.timer_job = self.after(1000, self._tick)
            return

        self._in_tick = True
        try:
            if getattr(self, "game_has_ended", False):
                self.stop_timer()
                return

            self.time_left -= 1
            self._update_timer_label(self.time_left)
            
            # 60秒→オレンジ / 10秒→赤 / それ以外→元色
            if self.time_left <= 10:
               self.timer_label.configure(text_color="#DC0B0B")   # 赤
            elif self.time_left <= 60:
               self.timer_label.configure(text_color="#E67E22")   # オレンジ
            else:
               self.timer_label.configure(text_color=self.timer_default_color)  # 元色

            
            if self.time_left <= 0:
               self.end_game(time_up=True)
               self.stop_timer()
               return

            # 次の tick を予約
            self.timer_job = self.after(1000, self._tick)
        finally:
            self._in_tick = False







    def stop_timer(self):
            """タイマー停止"""
            if self.timer_job is not None:
                try:
                    self.after_cancel(self.timer_job)
                except Exception:
                    pass
            self.timer_job = None



    def end_game(self, time_up: bool = False, cleared: bool = False):

        print(
            f"DEBUG end_game: buttons count = {len(getattr(self, 'pool_buttons', []))}"
        )

        # 重複終了ガード
        if self.game_has_ended:
            return
        self.game_has_ended = True

        self.cancel_flash_timer()  # タイマー予約を止める

        



        # ★追加：フラッシュ/カウントダウンの状態を完全にリセット
        self.flash_step = ""
        self.is_tile_locked = False
        if hasattr(self, 'cancel_flash_timer'):
            self.cancel_flash_timer()



        self._update_result()

     # ──【終了時：画面のタイルをきれいに消去】──
        if hasattr(self, "pool"):
            for child in self.pool.winfo_children():
                child.destroy()
        self.pool_buttons = []
                            

        # 予約されているUI再構築（_rebuild_round）や音声再生があれば止める
        if hasattr(self, 'cancel_flash_timer'):
            self.cancel_flash_timer()

        # タイマー停止＆次回のために時間設定UIを戻す
        self.stop_timer()
        self._set_time_controls_enabled(True)

        # UI・サウンド停止
        self.answer_btn.configure(state="disabled")
        self.giveup_btn.configure(state="disabled")
        self.stop_bgm()

        # 同じ問題ループを防ぐため、シード値をクリア
        self.last_seed = None

       

        if hasattr(self, 'selected_words'):
            self.selected_words = []
        if hasattr(self, 'selected'):
            self.selected.clear()
        if hasattr(self, 'used'):
            self.used.clear()
            self.selected_indices.clear()

        # ラベル類の消去
        if hasattr(self, 'picked_label'):
            self.picked_label.configure(text="")
        if hasattr(self, 'japanese_label'):
            self.japanese_label.configure(text="")
        if hasattr(self, 'result_label'):
            self.result_label.configure(text="")

        # ──【終了分岐：time_up / cleared / game_over】──
        if time_up:
            gameendsound.play()
            praise = self._final_praise_en(self.score)
            self.correct_sentence_label.configure(
                text=(
                    f"TIME'S UP!\n"
                    f"{praise}\n"
                    f"SCORE: {self.score}\n"
                    f"PRESS NEW GAME TO RESTART."
                )
            )


        if time_up or cleared:
            self._save_highscore_if_best()
            self.update_highscore_ui()

        


            # ★ 追加：残数を見る前に、画面・データの最新化関数を先に呼んで同期させる！
            if hasattr(self, 'refresh_grammar_state'):
                self.refresh_grammar_state()
            if hasattr(self, 'update_progress_ui'):
                self.update_progress_ui()

            # ここで最新の残り問題数を取得
            remaining_candidates = self.get_filtered_candidates()

            if len(remaining_candidates) == 0:
                # ★ 1回目でもきっちり 0 問を検知して完全制覇！
                gameendsound.play()
                self.question_label.configure(
                    text="★ SET PERFECTLY ACQUIRED! ★", 
                    text_color="#F1C40F",
                    font=("Segoe UI", 24, "bold")   # ★ 文字サイズを大きく（28pt・太字
                )
                self.message_label.configure(
                    text="All target sentences acquired under this setting!",
                    text_color="#2ECC71",
                    font=("Segoe UI", 20, "bold")   # ★ 読みやすい大きさに設定
                )
            else:
                # ★ 本当に不合格の問題が残っている場合
                gameendsound.play()
                self.question_label.configure(
                    text="ROUND COMPLETED!", text_color="#3498DB"
                )
                s_plural = "sentence" if len(remaining_candidates) == 1 else "sentences"
                self.message_label.configure(
                    text=f"{len(remaining_candidates)} {s_plural} remaining. Hit NEW GAME to acquire!",
                    text_color="#E67E22",
                    font=("Segoe UI", 20, "bold")   # ★ 読みやすい大きさに設定
                )


        

        else:
            # ギブアップやミス上限で終了した場合
            gameoversound.play()
            self.correct_sentence_label.configure(
                text=(
                    f"SCORE: {self.score}\n"
                    "GAME OVER! PRESS NEW GAME TO RESTART.\n\n"
                    f"THE ANSWER WAS:\n{self.sentence}"
                )
            )

        # 終了時にプルダウンの件数・選択肢を最新化
        if hasattr(self, 'refresh_grammar_state'):
            self.refresh_grammar_state()
        self.update_progress_ui()
    
    # ★ 力技で上書き！「READY... 3」を即座に消し去る
        if hasattr(self, "question_label"):
                self.question_label.configure(
                    text="SET CLEAR!"
                )  # 空文字にするか、"CONGRATULATIONS!" などお好みで
    

    def theend_game2(self):
        if self.game_has_ended:
            return
        self.game_has_ended = True
        self.stop_timer()
        self.last_seed = self.current_seed

        self.correct_sentence_label.configure(
            text=(f"THE ANSWER IS\n{self.sentence}\n"
                  f"SCORE: {self.score}\n"
                  "GAME OVER")
        )
        self.answer_btn.configure(state="disabled")
        self.giveup_btn.configure(state="disabled")   # ★ 追加（時間切れ終了でも無効化）
        self.stop_bgm()




        # === 2) 制御系ユーティリティ ===
    def _set_time_controls_enabled(self, enabled: bool):
        state = "normal" if enabled else "disabled"
        for rb in self.time_rbs:
            rb.configure(state=state)

        # ★追加：ゲーム中はプルダウンを無効化、終了/待機時に有効化
        if hasattr(self, 'grammar_menu'):
            self.grammar_menu.configure(state=state)



    def _on_time_changed(self):
    # ラジオを切り替えたとき（ゲーム開始前の想定）
        mins = self.game_minutes.get()
        self.time_left = mins * 60
        self._update_timer_label(self.time_left)

        self.update_highscore_ui()




    def _update_timer_label(self, secs: int):
        if secs < 0:
           secs = 0
        m, s = divmod(secs, 60)
        self.timer_text.set(f"TIME: {m:02d}:{s:02d}")

    

    def _final_praise_en(self, score: int) -> str:
        """
        Time Up 専用：最終スコアに応じた英語の褒め言葉を返す。
        15分基準で正規化して判定。難易度ラジオボタンに応じて倍率を適用。
        Easy=1.0 / Beginner=1.25 / Intermediate=1.5 / Normal=1.75
        """
        # 制限時間（分）
        try:
            minutes = int(self.game_minutes.get())
        except Exception:
            minutes = 15
        minutes = max(1, minutes)

        # --- 難易度倍率（つづりゆらぎ対応）---
        try:
            lv = str(self.level_var.get()).strip().lower()
        except Exception:
            lv = "random"  # デフォルトをNormalに

        mult_table = {
            "easy": 1.00,
            "beginner": 1.25,
            "high_beginner": 1.375,
            "intermediate": 1.50,
            "random": 1.75,
            "advanced": 2.0,
        }
        mult = mult_table.get(lv, 1.00)  # 未定義は等倍

        # 倍率を掛けてから 15分換算
        adjusted = int(round(score * mult))
        norm_score = int(round(adjusted * 15 / minutes))

        # ランク判定
        
        if norm_score >= 1400:
            options = [
                "RANK: AAA  Legendary focus! Unstoppable!",
                "RANK: AAA  Incredible! You crushed it!",
                "RANK: AAA  Godlike precision! Absolute mastery!",
                "RANK: AAA  Flawless execution! You're in the zone!",
                "RANK: AAA  Mind-blowing speed! Pure perfection!"
            ]
        elif norm_score >= 1100:
            options = [
                "RANK: AA  Outstanding performance!",
                "RANK: AA  Top-tier play!",
                "RANK: AA  Lightning fast! Superb accuracy!",
                "RANK: AA  Phenomenal skill! Almost unbeatable!",
                "RANK: AA  Brilliant run! You're dominating!"
            ]
        elif norm_score >= 800:
            options = [
                "RANK: A  Excellent run! You're on fire!",
                "RANK: A  Great momentum!",
                "RANK: A  Fantastic focus! Keep pushing!",
                "RANK: A  Sharp mind, quick reflexes!",
                "RANK: A  Impressive work! Victory in sight!"
            ]
        elif norm_score >= 500:
            options = [
                "RANK: B  Nice work! Steady and sharp!",
                "RANK: B  Well played!",
                "RANK: B  Strong effort! Finding your rhythm!",
                "RANK: B  Way to go! Getting smoother every time!",
                "RANK: B  Good pacing! Keep the vibe going!"
            ]
        elif norm_score >= 200:
            options = [
                "RANK: C  Good effort! Keep it up!",
                "RANK: C  Solid progress!",
                "RANK: C  Nice warm-up! You're building speed!",
                "RANK: C  Step by step! You're on the right track!",
                "RANK: C  Decent run! Ready for the next challenge?"
            ]
        elif norm_score > 0:
            options = [
                "RANK: D  Solid start! Build on this!",
                "RANK: D  You're getting there!",
                "RANK: D  First step taken! Keep moving forward!",
                "RANK: D  Every master started here. Practice makes perfect!",
                "RANK: D  Good hustle! Focus and try again!"
            ]
        else:
            options = [
                "RANK: F  Tough round—but you've got this next time!",
                "RANK: F  Shake it off and come back stronger!",
                "RANK: F  Don't give up! Reset and reload!",
                "RANK: F  Mistakes are proof you're trying. Go again!",
                "RANK: F  A temporary bump in the road—your comeback starts now!"
            ]

        return random.choice(options)
       




    def _update_praise(self):
        msg, color = self._praise_for_score(self.score)
        self.praise_label.configure(text=msg, text_color=color)

    def on_close(self):
        try:
            self.stop_bgm()
            pygame.mixer.quit()
            pygame.quit()
        except:
            pass
        self.destroy()





    def set_tiles_disabled_style(self):
        """フラッシュ表示中：すべてのプールタイルをグレーアウト（操作不能）にする"""
        if hasattr(self, 'pool_buttons') and self.pool_buttons:
            for btn in self.pool_buttons:

                hide_color = "#C7C7C8"
                try:
                    btn.configure(
                       
                        state="disabled",
                        fg_color= hide_color, 
                        text_color= hide_color,
                    )
                except Exception:
                    pass

    def set_tiles_enabled_style(self):
        """解答開始時：すべてのプールタイルを通常表示（操作可能）に戻す"""
        if hasattr(self, 'pool_buttons') and self.pool_buttons:
            for btn in self.pool_buttons:
                try:
                    btn.configure(
                        state="normal",
                        fg_color="white",
                        text_color=TEXT
                    )
                except Exception:
                    pass


    def start_flash_timer(self):

        import traceback

        print("=== 犯人の呼び出し履歴 ===")
        traceback.print_stack(limit=4)
        print("========================")


        """ステップ①: カウントダウン開始 (READY... 3, 2, 1)"""
        self.cancel_flash_timer()

        mode = self._active_mode()
        is_flash = (mode == "flash")
        is_listen = (mode == "listen")

        # ★通常モード（どちらもOFF）のときは READY 処理を完全にスキップして脱出
        if not (is_flash or is_listen):
            self.flash_step = ""
            self.is_tile_locked = False
            return

        # タイルを一時的にロック
        self.is_tile_locked = True
        self.set_tiles_disabled_style()

        # タイマーステップとカウントの初期化
        self.flash_step = "READY"  # 現在のフェーズ: "READY" または "SHOW"
        self.flash_count = 3

        # 画面表示を READY に設定（FLASH / LISTEN モード時のみ通過）
        if hasattr(self, 'result_label'):
            self.result_label.configure(
                text=f"READY... {self.flash_count}", 
                text_color="#E67E22"
            )

        # 1秒ごとにタイマーを更新
        self.flash_timer_job = self.after(1000, self.update_flash_timer)
   


    def update_flash_timer(self):
        """カウントダウン＆表示時間タイマー処理"""

        # ★追加：ゲーム終了時またはフラッシュ解除時は即座に停止して何もしない
        if getattr(self, "game_has_ended", False) or not getattr(
            self, "flash_step", ""
        ):
            return


        self.flash_count -= 1

        if self.flash_count > 0:
            if self.flash_step == "READY":
                if hasattr(self, 'result_label'):
                    self.result_label.configure(
                        text=f"READY... {self.flash_count}", 
                        text_color="#E67E22"
                    )
            self.flash_timer_job = self.after(1000, self.update_flash_timer)
        else:
            if self.flash_step == "READY":
                # --- LISTEN MODE の場合 ---
                # --- LISTEN MODE の場合 ---
                if self._active_mode() == "listen":
                    if hasattr(self, 'result_label') and not self.selected:
                        self.result_label.configure(
                            text="[ LISTEN & RECONSTRUCT! ]", 
                            text_color="#2980B9"
                        )

                    # 音声再生をスタート
                    self.speak_sentence()
                   
                    # 1.5秒後に最初のチェックを行う
                    self.flash_timer_job = self.after(1500, self.check_audio_playing)

                # --- FLASH MODE の場合 ---
                else:
                    self.flash_step = "SHOW"
                    self._update_result()

                    # 単語数に応じた表示秒数を設定
                    word_count = len(getattr(self, 'words', [])) or 5
                    if word_count <= 5:
                        show_sec = 3
                    elif word_count <= 8:
                        show_sec = 4
                    elif word_count <= 10:
                        show_sec = 6
                    elif word_count <= 13:
                        show_sec = 7
                    elif word_count <= 16:
                        show_sec = 8
                    else:
                        show_sec = 10

                    self.flash_count = show_sec
                    self.flash_timer_job = self.after(1000, self.update_flash_timer)

            elif self.flash_step == "SHOW":
                # FLASH MODE: 表示時間が終了したらロック解除
                self.hide_question_text()



    def check_audio_playing(self):
        """LISTEN MODE用: 音声再生中かどうかをチェックして終了時にロック解除"""
        try:
            # pygameで音声が再生中かチェック
            if pygame.mixer.music.get_busy():
                # まだ再生中の場合は、1.5秒（1500ms）待ってから再確認
                self.flash_timer_job = self.after(1500, self.check_audio_playing)
            else:
                # 再生が完全に終わったらタイルのロックを解除して解答開始
                self.hide_question_text()
        except Exception:
            self.hide_question_text()

    

    def hide_question_text(self):
        """最終ステップ: 伏字化して解答スタート"""
        self.flash_timer_job = None
        
        # タイルのロック解除
        self.is_tile_locked = False
        self.set_tiles_enabled_style()

        # 時間計測スタート
        self.round_start_time = time.perf_counter()
        self.start_round_timer()  # ← ここに追加
      
        # ① LISTEN MODE の場合
        if self._active_mode() == "listen":
            if hasattr(self, 'result_label') and not self.selected:
                self.result_label.configure(
                    text="[ LISTEN & RECONSTRUCT! ]", 
                    text_color="#2980B9"
                )
            

        # ② FLASH MODE の場合（表示時間が終わったので伏字にする）
        # ② FLASH MODE の場合（表示時間が終わったので伏字にする）
        elif self._active_mode() == "flash":
            if hasattr(self, 'result_label') and not self.selected:
                self.result_label.configure(
                    text="[ MEMORIZE & RECONSTRUCT! ]", 
                    text_color="#C0392B"
                )

        # ③ 通常モードの場合
        else:
            self._update_result()




    

    def _run_countdown(self, count):
        """1秒ごとに3, 2, 1を表示し、終了後に英文表示タイマーを起動"""
        if count > 0:
            # カウントダウン中の文字表示（大きく目立つ色で表示）
            self.result_label.configure(text=f"READY... {count}", text_color="#E67E22")
            # 1000ms (1秒) 後に次のカウントを実行
            self.cd_timer_job = self.after(1000, self._run_countdown, count - 1)
        else:
            self.cd_timer_job = None
            # カウント終了！画面を更新して本文を表示し、FLASHタイマーをスタート
            
            
            # --- 単語数に応じた表示時間の設定 ---
            word_count = len(getattr(self, 'words', [])) or 5
            if word_count <= 5:
                delay_ms = 3000   # 5語以下：3秒
            elif word_count <= 8:
                delay_ms = 4500   # 6〜8語：4.5秒
            elif word_count <= 10:
                delay_ms = 6000   # 9〜10語：6秒
            elif word_count <= 13:
                delay_ms = 7000   # 11〜13語：7秒
            elif word_count <= 16:
                delay_ms = 8000   # 14〜16語：8秒
            else:
                delay_ms = 10000   # 17語以上：10秒

            self.flash_timer_job = self.after(delay_ms, self.hide_question_text)

            self._update_result()



    


    def cancel_flash_timer(self):

        self.stop_round_timer()

        # カウントダウンタイマーのキャンセル
        if hasattr(self, 'cd_timer_job') and self.cd_timer_job is not None:
            self.after_cancel(self.cd_timer_job)
            self.cd_timer_job = None

        # 5秒タイマーのキャンセル
        if hasattr(self, 'flash_timer_job') and self.flash_timer_job is not None:
            self.after_cancel(self.flash_timer_job)
            self.flash_timer_job = None

        # ★ タイマーキャンセル時はタイルのロックも解除する
        self.is_tile_locked = False

# ★ キャンセル時も確実に通常の操作可能カラーに戻す
        self.set_tiles_enabled_style()

    
    
    def restore_question_text(self):
        """表示の初期化（タイマー解除時用）"""
        pass




       
       



   
    def _update_mode_buttons(self):
        """選択中のモードボタンだけを青信号のような青緑にする"""
        current = self.play_mode.get()
        active_fg = "#27C7C2"       # 作動中：明るい青緑（信号機の青寄り）
        active_hover = "#00A383"    # ホバー時：少し濃い青緑
        active_border = "#00695C"   # 作動中の縁：深い青緑

        idle_fg = "#B8D8C6"         # 待機中：控えめな薄グリーン
        idle_hover = "#9FC8B1"
        idle_border = "#7DA890"     # 待機中の縁：落ち着いたグリーン

        for key, btn in self.mode_buttons.items():
            if key == current:
                btn.configure(
                    fg_color=active_fg,
                    hover_color=active_hover,
                    text_color="#FFFFFF",
                    border_width=2,
                    border_color=active_border,
                )
            else:
                btn.configure(
                    fg_color=idle_fg,
                    hover_color=idle_hover,
                    text_color="#1C1C1C",
                    border_width=2,
                    border_color=idle_border,
                )
           

        for key, btn in self.mode_buttons.items():
            if key == current:
                btn.configure(
                    fg_color=active_fg,
                    hover_color=active_hover,
                    text_color="#FFFFFF",
                )
            else:
                btn.configure(
                    fg_color=idle_fg,
                    hover_color=idle_hover,
                    text_color="#1C1C1C",
                )

    def select_mode(self, mode: str):
        """モードボタンが押された時の処理"""
        if self.play_mode.get() == mode:
            return  # 同じボタンを押したら何もしない
        
        self.play_mode.set(mode)
        self.cancel_flash_timer()
        

        # 既存コードとの互換用フラグも同期
        self.flash_mode.set(mode == "flash")
        self.listening_mode.set(mode == "listen")

        if mode == "sparta":
            self.sparta_bag.clear()
            self.sparta_last_mode = None
            self.sparta_streak = 0
        else:
            self.current_round_mode = mode

        self._update_mode_buttons()
        self._update_lifeline_ui()  # ← ★ これをここに追加！

        # ゲーム中なら即座に次のラウンドへ反映
        if not getattr(self, "game_has_ended", True):
            self.reset_round()

        self.update_highscore_ui()




    def _active_mode(self) -> str:
        """このラウンドで実際に使うモード ('normal' / 'flash' / 'listen') を返す"""
        if self.play_mode.get() == "sparta":
            return getattr(self, "current_round_mode", "normal")
        return self.play_mode.get()

    def _refill_sparta_bag(self):
        """20問で N15% (3) / F35% (7) / L50% (10) になる袋を作る"""
        self.sparta_bag = (
            ["normal"] * 3 +
            ["flash"] * 7 +
            ["listen"] * 10
        )
        random.shuffle(self.sparta_bag)

    def _next_sparta_mode(self) -> str:
        """袋から次のモードを引く（連続制限つき）"""
        if not self.sparta_bag:
            self._refill_sparta_bag()

        max_streak = {"listen": 2, "flash": 2, "normal": 1}
        pick_idx = 0
        if self.sparta_last_mode and self.sparta_streak >= max_streak.get(self.sparta_last_mode, 2):
            for i, m in enumerate(self.sparta_bag):
                if m != self.sparta_last_mode:
                    pick_idx = i
                    break

        mode = self.sparta_bag.pop(pick_idx)
        if mode == self.sparta_last_mode:
            self.sparta_streak += 1
        else:
            self.sparta_last_mode = mode
            self.sparta_streak = 1
        return mode





    

    def apply_listening_mode_ui(self):
        """LISTEN MODE 時の表示処理"""
        if hasattr(self, 'result_label') and not getattr(self, "game_has_ended", False):
            # まだ一度も単語を選んでいない場合、または途中操作時に伏字化
            if not self.selected:
                self.result_label.configure(
                    text="[ LISTEN & RECONSTRUCT! ]", 
                    text_color="#2980B9"  # 青系の視覚表示
                )



    def update_progress_ui(self):
        """テキストファイルを見て、画面のラベルを最新の数字に書き換える"""
        # 1. 今までに習得した数を取得して称号を決める
        acquired_cnt = get_acquired_count()
        rank_info = get_rank_info(acquired_cnt)

        # 2. active.txt の残り行数を数える
        remaining_cnt = 0
        if os.path.exists(ACTIVE_FILE):
            with open(ACTIVE_FILE, "r", encoding="utf-8") as f:
                remaining_cnt = sum(1 for line in f if line.strip())

        # 3. 画面のラベルの文字を書き換える
        self.progress_label.configure(
            text=(
                f"[{rank_info['title']}] Rank {rank_info['rank']}   |   "
                f"Remaining: {remaining_cnt}   |   Acquired: {acquired_cnt}"
            )
        )

        # ★修正：ゲームプレイ中はプルダウンの再構築（refresh）を走らせない！
        # （trace_add が暴発して end_game が誤爆するのを防ぐ）
        if getattr(self, 'game_has_ended', True):
            if hasattr(self, 'refresh_grammar_state'):
                self.refresh_grammar_state() 



    
    
    
    
    
    
    
    
    def _highscore_key(self) -> str:
        mode = self.play_mode.get()
        level = self.level_var.get()
        mins = self.game_minutes.get()
        return f"{mode}_{level}_{mins}"

    def _load_highscores(self) -> dict:
        if not os.path.exists(HIGHSCORE_FILE):
            return {}
        try:
            with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _save_highscore_if_best(self) -> bool:
        """今回のスコアが自己ベストなら保存して True を返す"""
        if self.question_count == 0:
            return False

        scores = self._load_highscores()
        key = self._highscore_key()
        prev = scores.get(key)

        is_new = (prev is None) or (self.score > prev.get("score", -999999))
        if is_new:
            scores[key] = {
                "score": self.score,
                "correct": self.correct_count,
                "questions": self.question_count,
                "avg": round(self._avg_time(), 1),
            }
            with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
                json.dump(scores, f, ensure_ascii=False, indent=2)
        return is_new

    def update_highscore_ui(self):
        if not hasattr(self, "highscore_label"):
            return
        scores = self._load_highscores()
        key = self._highscore_key()
        best = scores.get(key)

        mode_txt = self.play_mode.get().upper()
        level_txt = self.level_var.get()
        mins = self.game_minutes.get()

        if best:
            self.highscore_label.configure(
                text=(
                    f"BEST SCORE ({mode_txt} / {level_txt} / {mins}m)"
                    f"  CORRECT: {best['correct']}/{best['questions']}  |  "
                    f"AVG: {best['avg']:.1f}s  |  "
                    f"SCORE: {best['score']}"
                ),
                text_color="#1C5C86",  # 濃いネイビー（紺色）
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            )
        else:
            self.highscore_label.configure(
                text_color="#1C5C86",  # 濃いネイビー（紺色）
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text=f"BEST SCORE ({mode_txt} / {level_txt} / {mins}m)" 
                )
                








    def _get_round_time_limit(self):
        limit = self.round_time_limits.get(self.level_var.get(), None)
        if not limit:
            return None
        if self.play_mode.get() == "sparta":
            return max(10, limit - 5)  # SPARTAだけ5秒短縮（最低10秒は残す）
        return limit

    

    def start_round_timer(self):
        self.stop_round_timer()
        if getattr(self, "game_has_ended", False):
            return
        limit = self._get_round_time_limit()
        if not limit:
            return
        self.round_time_limit = limit
        self.round_time_left = limit
        self._update_round_timer_text()
        self.round_timer_job = self.after(1000, self._tick_round_timer)

    def _tick_round_timer(self):
        if getattr(self, "game_has_ended", False):
            self.stop_round_timer()
            return
        self.round_time_left -= 1
        if self.round_time_left <= 0:
            self.stop_round_timer()
            self._on_round_timeout()
            return
        self._update_round_timer_text()
        self.round_timer_job = self.after(1000, self._tick_round_timer)





    def _get_timer_color(self, active=True):
        if self.play_mode.get() == "sparta":
            return "#E57D27"  # SPARTA時は待機中も動作中もオレンジを基本色にする
        return "#1B4F72" if active else "#95A5A6"

    def _update_round_timer_text(self):
        if self.round_time_left <= 5:
            color = "#C0392B"  # 残り5秒以下は赤で警告
        else:
            color = self._get_timer_color(active=True)

        self.round_timer_label.configure(
            text=f"⏱ {self.round_time_left:02d}",
            text_color=color,
        )

    def stop_round_timer(self):
        if getattr(self, "round_timer_job", None) is not None:
            try:
                self.after_cancel(self.round_timer_job)
            except Exception:
                pass
            self.round_timer_job = None
        if hasattr(self, "round_timer_label"):
            self.round_timer_label.configure(
                text="⏱ --",
                text_color=self._get_timer_color(active=False),
            )

        self._update_lifeline_ui()
    

    def _update_round_timer_visibility(self):
        if not hasattr(self, "round_timer_label"):
            return

        hide = self.level_var.get() in ("easy", "beginner", "random")
        if hide:
            self.round_timer_label.pack_forget()
        else:
            if not self.round_timer_label.winfo_manager():
                # 元の位置（件数ラベルのすぐ右）に戻す
                self.round_timer_label.pack(
                    side="left",
                    padx=(5, 0),
                    after=self.grammar_count_label,
                )



    def _on_round_timeout(self):
        self.cancel_flash_timer()
        wrongsound.play()
        self.question_count += 1
        self.last_gain = -15
        self.score += -15
        self.correct_sentence_label.configure(text=f"THE ANSWER IS\n{self.sentence}")
        self._update_score_ui()
        self._count_strike_and_next("TIME OUT → -15 pts")







    def use_lifeline(self, event=None):
      
        if self.play_mode.get() != "sparta":
          return
        if self.lifeline_left <= 0:
          return
        if getattr(self, "round_timer_job", None) is None:
          return
        if getattr(self, "game_has_ended", False):
          return
    
   
        # 現在の秒数分だけ延長する
        self.round_time_left += self.lifeline_bonus


       # 命綱発動の6連符メロディを鳴らす
        self._play_lifeline_melody()
       

        # +6〜+8秒のときは秒数だけ1減らす（残り3回は無傷）
        if self.lifeline_bonus > 5:
            self.lifeline_bonus -= 1
        else:
            # +5秒のときだけ残り回数を減らす
            self.lifeline_left -= 1

        self._update_round_timer_text()
        self._update_lifeline_ui()





    def reset_lifelines(self):
        self.lifeline_left = 3
        self.lifeline_bonus = 5
        self._update_lifeline_ui()

    
    def _update_lifeline_ui(self):
        if not hasattr(self, "lifeline_btn"):
            return

        is_sparta = (
            self.play_mode.get() == "sparta"
            and self.level_var.get() not in ("easy", "beginner" , "random")
        )

        if not is_sparta:
            self.lifeline_btn.pack_forget()
            return

        if not self.lifeline_btn.winfo_manager():
            self.lifeline_btn.pack(side="left", padx=(8, 0))

        # +5〜+8秒のグラデーション配色（緑 → 黄緑 → 黄色寄りの緑 → 黄色）
        bonus_colors = {
            5: ("#24EB77", "#1AB259"),  # 緑（通常）
            6: ("#86EE46", "#63B82E"),  # 黄緑
            7: ("#DAF04C", "#A9BB33"),  # 黄色に近い緑
            8: ("#F7D138", "#CBA81C"),  # 黄色（MAX）
            9:  ("#FDEE99", "#E6CA3C"),  # 明るい発光イエロー
            10: ("#FEFBED", "#EAE4C8"),  # 白熱（MAX）
        }

        if self.lifeline_left > 0:
            btn_fg, btn_hover = bonus_colors.get(
                self.lifeline_bonus, ("#F1C40F", "#C9A30A")
            )
            self.lifeline_btn.configure(
                text=f"+{self.lifeline_bonus}sec ({self.lifeline_left})",
                state="normal",
                fg_color=btn_fg,
                hover_color=btn_hover,
                text_color="#080808",
            )
        else:
            self.lifeline_btn.configure(
                text="+5sec (0)",
                state="disabled",
                fg_color="#7F8C8D",
                text_color="#E5E7E9",
            )


    

    def _make_pitched_sound(self, base_sound, speed=1.45):
        """既存の効果音(Sound)のピッチ・速度を変えて新しいSoundを返す"""
        try:
            init = pygame.mixer.get_init()
            if init is None or base_sound is None:
                return None
            freq, fmt, channels = init
            raw = base_sound.get_raw()
            if not raw:
                return None

            # 16bit PCM前提で1フレーム単位に並べて間引き／補間
            sample_width = abs(fmt) // 8
            frame_size = sample_width * channels
            total_frames = len(raw) // frame_size
            if total_frames <= 0:
                return None

            new_frames = max(1, int(total_frames / speed))
            out = bytearray(new_frames * frame_size)
            for i in range(new_frames):
                src_idx = min(total_frames - 1, int(i * speed))
                s = src_idx * frame_size
                d = i * frame_size
                out[d : d + frame_size] = raw[s : s + frame_size]

            return pygame.mixer.Sound(buffer=bytes(out))
        except Exception as e:
            print("lifeline_sound error:", e)
            return None


    def _play_lifeline_melody(self, step=0):
        if step >= len(self.lifeline_melody):
            return

        semitone = self.lifeline_melody[step]

        # 半音ごとに初回だけ生成してキャッシュ
        if semitone not in self._lifeline_sound_cache:
            speed = 2.0 ** (semitone / 7.0)
            snd = self._make_pitched_sound(shufflesound, speed=speed)
            if snd is not None:
                snd.set_volume(0.9)
            self._lifeline_sound_cache[semitone] = snd

        snd = self._lifeline_sound_cache.get(semitone)
        if snd is not None:
            try:
                snd.play()
            except Exception as e:
                print("lifeline_sound play error:", e)

        # 次の音を予約
        if step + 1 < len(self.lifeline_melody):
            self.after(self.lifeline_step_ms, self._play_lifeline_melody, step + 1)





if __name__ == "__main__":
    ESBApp().mainloop()
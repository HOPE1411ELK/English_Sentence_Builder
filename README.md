# English Sentence Builder

A lightweight desktop app for practicing English sentence structure by rearranging words into correct sentences.
Designed for focused, distraction-free learning.

## Overview
English Sentence Builder is an interactive English learning app where you build correct sentences by arranging scrambled words in the proper order. Click the shuffled words in sequence to complete the sentence. Sound feedback for correct and incorrect answers helps you develop a natural sense of English word order.

<img width="3200" height="1800" alt="2026-12-31_16-14-28" src="https://github.com/user-attachments/assets/56f61127-95fd-4e87-87f5-35147ca0f6fa" />



## Features & Modes
- **Practice English Sentence Order**: Train your natural sense of English word order through interactive word arrangement.
- **Immediate Sound Feedback**: Instant audio cues for correct and incorrect answers help keep your rhythm.
- **Simple & Focused UI**: Clean, distraction-free interface designed for maximum concentration.
- **Performance & High Score Tracking**: Automatically tracks accuracy rate, average response time per sentence, and saves your best `SCORE` locally (`highscores.json`) for each mode, level, and time limit.
- **Normal Mode**: The standard mode where you rearrange scrambled words into the correct sentence at your own pace—ideal for building foundational grammar and word-order intuition.
- **Flash Mode**: Displays the target sentence briefly to train instant sentence recall, reading speed, and quick comprehension.
- **Listen Mode**: Plays the target audio first so you can build sentences using auditory clues and strengthen listening comprehension.
- **SPARTA Mode**: A mixed training mode that randomly combines Normal, Flash, and Listen modes to push your listening, reading, and sentence-building reflexes all at once.
- **UNDO Button**: Quickly revert your last selected word tile to fix misclicks smoothly.

## How to Play
1. Choose your preferred **Study Mode**, **Level**, and **Time Limit**, then click **NEW GAME** to start.
2. Scrambled words are displayed. Click the words in the correct order to form a complete sentence. Use **UNDO** if you want to remove the last word you placed.
3. If correct, a sound plays and the next sentence appears.
4. **Question Style**: Before starting a game, you can choose whether clicking **NEW GAME** will:
   - Restart questions in the same order (**SAME SEQUENCE**), or
   - Shuffle them completely (**RANDOM SEQUENCE**).
5. **Study Modes**: Choose your preferred learning style:
   - **Normal Mode**: Standard word-reordering practice.
   - **Flash Mode**: Train quick visual comprehension and memory.
   - **Listen Mode**: Train your ear before building the sentence.
   - **SPARTA Mode**: Limit audio replays for higher-intensity practice.
6. **Selectable Session Timer (5 / 10 / 15 / 20 min)**: Choose a session length that fits your energy and focus level.
7. **Stats & Best Score**: After each session, the following statistics are shown:
   - **Accuracy**: Number of correct answers out of total questions.
   - **Average Time**: Average seconds spent per sentence.
   - **Score & Best Record**: Displays your session score and personal best for the selected condition.


## Requirements
- Python 3.10 or later
- pygame 2.6.1 or later
- customtkinter 5.2.2 or later

## Demo / Explanation Video
I explain why I made this app and how I use it for English learning in this short video:
▶️ Watch on YouTube

## Notes & Updates
- **Dec 30, 2026**: Added **SPARTA Mode** (limited replays), **UNDO** button, automatic local **high score tracking** (`highscores.json`).
- **Sep 21, 2026**: Added Flash Mode and Listen Mode for enhanced sentence recall and listening practice.
- **Jan 14, 2026**: Added original sound assets and sentence text to the repository. The game works immediately after cloning.

## Credits & Acknowledgements
### Music
- Repository music: HOPE1411ELK
- Executable file music: MaouDamashii (魔王魂)

### Special Thanks
- **Google Text-to-Speech (gTTS)**: Special thanks to Google for providing the text-to-speech technology that powers the audio features in this app.

## About the Executable File
This app is developed in Python and converted into an `.exe` file using PyInstaller.
Windows Defender or other antivirus software may display a security warning. This is a common false positive—the file is completely safe and free of malware.

## Contribution
Forks and pull requests are welcome! Small improvements, bug fixes, and learning-focused enhancements are greatly appreciated.
This project is developed by a non-native English learner. Feedback and suggestions are very welcome. If you find this app useful, I’d really appreciate a ⭐!

---

# 英語学習アプリ「English Sentence Builder」

「English Sentence Builder」は、英単語を正しい語順に並べて文章を作るゲーム感覚の英語学習アプリです。スクランブルされた単語を正しい順番にクリックして並べ替え、英文を完成させましょう。

## 🔹 特徴
- **語順感覚の習得**: 英語の語順感覚を楽しく直感的に身につけられます。
- **音で楽しく反復**: 正解・不正解に応じて効果音が鳴るので、リズム感覚で学べます。
- **シンプルで集中できるUI**: 余計な表示を削ぎ落とした、学習に没頭できるデザインです。
- **フラッシュモード (Flash Mode)**: 正解文を一瞬だけ表示して瞬時に記憶・語順を捉える、速読＆瞬間英作文トレーニングが可能です。
- **リッスンモード (Listen Mode)**: 最初に音声を聞いてから単語を並べ替える、リスニング強化に特化したモードです。
- **スパルタモード (SPARTA Mode)**: ノーマル並び替えモードとリッスンモード、フラッシュモードを組み合わせたモードです。より実戦的な負荷で処理スピードを鍛えられます。
- **UNDOボタン**: クリックミスや並べ替え間違いをひとつづつすぐに取り消せるようになりました。
- **ハイスコア自動保存**: モード・レベル・制限時間ごとの自己ベスト（`SCORE`）をローカル（`highscores.json`）に自動で記録・表示します。

## 🔹 こんな人におすすめ
- 英語の文法や語順に苦手意識がある人
- 単語の知識はあるけれど、パッと文章が作れない人（主に英語初級・中級者向け）
- 聴く力（リスニング）と語順処理スピードを同時に鍛えたい人
- 5分〜20分の短時間で集中して反復練習したい人

## 🔹 使い方・機能
1. アプリを起動すると、単語がバラバラに表示されます。
2. 単語をクリックして並べ替え、正しい英文を作成します。誤って選んだ単語は **UNDO** ボタンで1つずつ戻せます。
3. 正解すると効果音と共に次の問題へ進みます。
4. **学習スタイルの選択**:
   - 通常モードのほか、フラッシュモード、リッスンモード、スパルタモードに切り替えて様々な角度から英語脳を鍛えられます。
5. **クエスチョンモード**:
   - ニューゲームボタンをクリックした際に「以前と同じ問題順序」か「完全シャッフル」かを選択できます。
6. **セッションタイマー（5分 / 10分 / 15分 / 20分）**:
   - その日の体調や集中力に合わせてプレイ時間を選べます。
7. **成績・ベストスコア表示**:
   - セッション終了後、正解率（何問中何問正解か）、アベレージタイム（1問あたりの平均秒数）、スコアおよび条件別の自己ベストが表示されます。

## 🔹 ファイル実行環境
- Python 3.10 以降
- pygame 2.6.1 以降
- customtkinter 5.2.2 以降

## 🔹 デモ・解説動画
アプリを作った理由や英語学習での活用法について YouTube で紹介しています。
▶️ YouTubeで動画を見る

## 🔹 更新履歴・クレジット・謝辞
- **2026年12月30日**: **SPARTAモード**（ミックスモード）、**UNDO**ボタン、**ハイスコア自動保存機能**（`highscores.json`）を追加しました。
- **2026年9月21日**: 新モード「フラッシュモード」および「リッスンモード」を追加しました。
- **2026年1月14日**: オリジナル音源とセンテンステキストをリポジトリに追加しました。
- **リポジトリ音楽**: HOPE1411ELK
- **実行ファイル音楽**: 魔王魂
- **謝辞 (Google Text-to-Speech)**: アプリ内の英語音声機能において、Googleのテキスト読み上げ技術（API）を活用させていただいています。素晴らしいインフラを提供してくれているGoogleに感謝いたします。

## 🔹 実行ファイル（.exe）について
本アプリは Python で開発され、PyInstaller を使って `.exe` に変換しています。Windows Defender などのセキュリティ警告が表示される場合がありますが、誤検知（ウイルスではありません）ですので安心してご使用ください。

フォークやプルリクエストも大歓迎です！

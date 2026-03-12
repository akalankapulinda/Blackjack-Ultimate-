![Python](https://img.shields.io/badge/Python-3.9+-blue)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green)
![License](https://img.shields.io/badge/License-MIT-yellow)
<img width="1920" height="1080" alt="Screenshot (140)" src="https://github.com/user-attachments/assets/dac42d07-29e1-43ce-8170-21a0e709528f" /># Blackjack-Ultimate
A casino-style Blackjack simulator developed in Python using Tkinter with betting, double down, and split hand features.

# ♠ Blackjack Ultimate (Python GUI)

A **fully featured Blackjack casino game** built with **Python and Tkinter**.

This project simulates a real casino Blackjack table with multiple decks, betting chips, split hands, and a graphical interface.

---

<img width="1920" height="1080" alt="Screenshot (142)" src="https://github.com/user-attachments/assets/7caa5280-e523-4c76-a294-ed3c081bc307" />


<img width="1920" height="1080" alt="Screenshot (140)" src="https://github.com/user-attachments/assets/9959f6e3-5b4f-471b-be10-13ba593a1a09" />


# 🎰 Features

✔ Real Blackjack rules
✔ Graphical interface using **Tkinter**
✔ Card images support
✔ Multi-deck gameplay (1,2,6,8 decks)
✔ Player betting system
✔ Split hands
✔ Double down
✔ Dealer AI logic
✔ Balance tracking
✔ Automatic deck reshuffle
✔ Text fallback if images are missing

---

# 🖼 Game Preview

Features included in the interface:

* Dealer and player areas
* Split hand support
* Card image rendering
* Balance and bet display
* Casino themed UI

---

# 🧠 Game Rules

Standard Blackjack rules are implemented:

* Goal: Reach **21 or closest without busting**
* Dealer must **hit until 17**
* Player options:

  * Hit
  * Stand
  * Double Down
  * Split
* Blackjack beats any other 21

---

# ⚙ Requirements

* Python **3.9+**
* Pillow

Install dependencies:

```
pip install -r requirements.txt
```

---

# ▶ How to Run

Clone the repository:

```
git clone https://github.com/YOUR_USERNAME/blackjack-ultimate.git
```

Go into the project:

```
cd blackjack-ultimate
```

Run the game:

```
python blackjack.py
```

---

# 🂡 Card Images

To enable **image mode**, place card PNG images inside the `cards/` folder.

Example naming:

```
AH.png   (Ace Hearts)
KD.png   (King Diamonds)
10S.png  (Ten Spades)
back.png (Card back)
```

If images are missing the game will automatically switch to **text mode**.

---

# 💰 Starting Balance

```
$2500
```

Betting chips:

* $5
* $25
* $100

---

# 🧩 Project Structure

```
blackjack-ultimate
│
├── blackjack.py
├── README.md
├── requirements.txt
└── cards/
```

---

# 🚀 Future Improvements

Possible upgrades:

* Insurance betting
* Sound effects
* Animations
* Card counting statistics
* Multiplayer support
* Online leaderboard
* PyInstaller executable build

---

# 📜 License

This project is open source under the MIT License.

---

# 👨‍💻 Author

Developed by **K.K.P**

Python Blackjack Casino Simulation Project.

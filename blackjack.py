
import tkinter as tk
from tkinter import messagebox, font
import random
from PIL import Image, ImageTk
import os

# =========================
# Game Logic Classes
# =========================
suits = {
    "Hearts": "♥",
    "Diamonds": "♦",
    "Clubs": "♣",
    "Spades": "♠"
}
ranks = ["2","3","4","5","6","7","8","9","10","J","Q","K","A"]
values = {
    "2":2,"3":3,"4":4,"5":5,"6":6,
    "7":7,"8":8,"9":9,"10":10,
    "J":10,"Q":10,"K":10,"A":11
}

class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.value = values[rank]
    def __str__(self):
        return f"{self.rank}{suits[self.suit]}"
    def get_image_name(self):
        suit_map = {"Hearts": "H", "Diamonds": "D", "Clubs": "C", "Spades": "S"}
        return f"{self.rank}{suit_map[self.suit]}"

class Deck:
    def __init__(self, num_decks=1):
        self.cards = []
        for _ in range(num_decks):
            for suit in suits:
                for rank in ranks:
                    self.cards.append(Card(suit, rank))
        random.shuffle(self.cards)
    def deal(self):
        if len(self.cards) == 0:
            return None
        return self.cards.pop()
    def size(self):
        return len(self.cards)

class Hand:
    def __init__(self):
        self.cards = []
        self.value = 0
        self.aces = 0
    def add_card(self, card):
        if card is None:
            return
        self.cards.append(card)
        self.value += card.value
        if card.rank == "A":
            self.aces += 1
        self.adjust_ace()
    def adjust_ace(self):
        while self.value > 21 and self.aces:
            self.value -= 10
            self.aces -= 1
    def clear(self):
        self.cards = []
        self.value = 0
        self.aces = 0

class Player:
    def __init__(self, balance=2500):
        self.balance = balance
        self.bet = 0

# =========================
# Deck Selection Dialog
# =========================
class DeckSelectionWindow:
    """Dialog to select number of decks"""
    def __init__(self, parent):
        self.parent = parent
        self.num_decks = None

        self.window = tk.Toplevel(parent)
        self.window.title("Select Number of Decks")
        self.window.geometry("450x500")
        self.window.configure(bg="#0B5F3F")
        self.window.resizable(False, False)

        # Make modal
        self.window.transient(parent)
        self.window.grab_set()

        # Handle close (X): pick default and close cleanly
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)

        self.create_widgets()

    def _on_close(self):
        # Default to 4 decks if user closes the dialog
        self.num_decks = 4
        self.window.destroy()

    def create_widgets(self):
        title_font = font.Font(family="Arial", size=18, weight="bold")
        title_label = tk.Label(self.window, text="🎰 SELECT DECKS 🎰",
                               font=title_font, fg="gold", bg="#0B5F3F")
        title_label.pack(pady=15)

        desc_font = font.Font(family="Arial", size=11)
        desc_label = tk.Label(self.window, text="Choose how many decks to use:",
                              font=desc_font, fg="white", bg="#0B5F3F")
        desc_label.pack(pady=10)

        buttons_frame = tk.Frame(self.window, bg="#0B5F3F")
        buttons_frame.pack(pady=15, padx=20, fill=tk.BOTH, expand=True)

        button_font = font.Font(family="Arial", size=11, weight="bold")
        deck_options = [
            ("1 Deck", 1, "#FF6B6B"),
            ("2 Decks", 2, "#4ECDC4"),
            ("6 Decks", 6, "#45B7D1"),
            ("8 Decks", 8, "#96CEB4"),
        ]
        for text, num, color in deck_options:
            btn = tk.Button(buttons_frame, text=text, width=20, height=2,
                            font=button_font, bg=color, fg="white",
                            command=lambda n=num: self.select_decks(n))
            btn.pack(pady=12, padx=10, fill=tk.X)

        info_font = font.Font(family="Arial", size=9, slant="italic")
        info_label = tk.Label(
            self.window,
            text="More decks = Longer game, Less card counting\nFewer decks = Shorter game, More card counting",
            font=info_font, fg="lightblue", bg="#0B5F3F", justify=tk.CENTER)
        info_label.pack(pady=15)

    def select_decks(self, num):
        self.num_decks = num
        print(f"✅ Selected: {num} deck(s)")
        self.window.destroy()

# =========================
# Main GUI
# =========================
class BlackjackGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Blackjack Ultimate")
        self.root.geometry("1200x800")
        self.root.configure(bg="#0B5F3F")

        # Make the window fill the screen if possible; set minimum size to avoid clipping
        try:
            self.root.state('zoomed')  # Windows
        except Exception:
            try:
                self.root.attributes('-zoomed', True)  # Some Linux
            except Exception:
                pass
        self.root.minsize(1100, 750)

        # Game variables
        self.num_decks = 4  # Default
        self.deck = None
        self.player = Player()
        self.player_hand = Hand()
        self.dealer_hand = Hand()
        self.split_hand = None
        self.active_hand = "main"
        self.game_active = False
        self.betting_phase = True
        self.current_bet = 0
        self.split_bet = 0

        # Card images cache
        self.card_images = {}
        self.use_text_cards = True
        self.load_card_images()

        # Show deck selection dialog
        self.show_deck_selection()

        self.create_ui()
        self.start_new_game()

        # Quit cleanly on X
        self.root.protocol("WM_DELETE_WINDOW", self.on_quit)

    def on_quit(self):
        self.root.destroy()

    def show_deck_selection(self):
        dialog = DeckSelectionWindow(self.root)
        self.root.wait_window(dialog.window)
        if dialog.num_decks:
            self.num_decks = dialog.num_decks
        else:
            self.num_decks = 4
            print("ℹ️ Using default: 4 decks")

    def find_cards_folder(self):
        """Find the cards folder in multiple locations"""
        possible_paths = [
            os.path.join(os.getcwd(), "cards"),
            os.path.join(os.path.dirname(__file__), "cards") if "__file__" in globals() else "",
            os.path.expanduser(r"C:\\Users\\Peoeye System\\Desktop\\blackjack\\cards"),
        ]
        for path in possible_paths:
            if path and os.path.exists(path):
                return path
        return None

    def load_card_images(self):
        """Load all card images from cards folder"""
        cards_dir = self.find_cards_folder()
        if not cards_dir:
            print("❌ Cards folder not found! Using TEXT MODE")
            self.use_text_cards = True
            return

        print("\n" + "=" * 60)
        print(f"✅ Found cards folder: {cards_dir}")
        print("=" * 60)
        try:
            files_in_dir = os.listdir(cards_dir)
            print(f"📊 Total files: {len(files_in_dir)}")
            png_files = [f for f in files_in_dir if f.lower().endswith('.png')]
            print(f"📊 PNG files: {len(png_files)}")
            if not png_files:
                print("❌ No PNG files found! Using TEXT MODE")
                self.use_text_cards = True
                return

            loaded = 0
            for filename in png_files:
                filepath = os.path.join(cards_dir, filename)
                try:
                    img = Image.open(filepath)
                    photo = ImageTk.PhotoImage(img)
                    card_name = filename[:-4]
                    self.card_images[card_name] = photo
                    loaded += 1
                except Exception as e:
                    print(f" ⚠️ Failed to load {filename}: {e}")

            if loaded > 0:
                self.use_text_cards = False
                print("\n" + "=" * 60)
                print(f"✅ SUCCESS! Loaded {loaded} card images")
                print("=" * 60 + "\n")
            else:
                self.use_text_cards = True
                print("\n❌ Failed to load any images. Using TEXT MODE\n")
        except Exception as e:
            print(f"❌ Error: {e}")
            self.use_text_cards = True

    def create_ui(self):
        # Top frame
        top_frame = tk.Frame(self.root, bg="#0B5F3F")
        top_frame.pack(pady=4)
        title_font = font.Font(family="Arial", size=24, weight="bold")
        title_label = tk.Label(top_frame, text="♠ BLACKJACK Ultimate By K.K.P ♠",
                               font=title_font, fg="gold", bg="#0B5F3F")
        title_label.pack()

        # (Removed MODE line per request)
        # mode_text = "🖼️ IMAGE MODE" if not self.use_text_cards else "📝 TEXT MODE"
        # mode_label = tk.Label(top_frame, text=mode_text,
        #                       font=("Arial", 9, "bold"), fg="lightblue", bg="#0B5F3F")
        # mode_label.pack()

        deck_font = font.Font(family="Arial", size=9)
        self.deck_label = tk.Label(self.root, text="Deck: 0 cards",
                                   font=deck_font, fg="white", bg="#0B5F3F")
        self.deck_label.pack()

        # Deck count label
        self.deck_count_label = tk.Label(
            self.root, text=f"Using: {self.num_decks} deck(s)",
            font=font.Font(family="Arial", size=9, weight="bold"),
            fg="lightgreen", bg="#0B5F3F")
        self.deck_count_label.pack()

        # Main game area (expandable)
        self.main_frame = tk.Frame(self.root, bg="#0B5F3F")
        self.main_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=4)

        # Dealer area
        dealer_frame = tk.LabelFrame(self.main_frame, text="DEALER",
                                     font=("Arial", 11, "bold"),
                                     fg="white", bg="#0B5F3F", borderwidth=2)
        dealer_frame.pack(fill=tk.X, pady=4)
        self.dealer_cards_frame = tk.Frame(dealer_frame, bg="#0B5F3F")
        self.dealer_cards_frame.pack(pady=10)
        self.dealer_value_label = tk.Label(dealer_frame, text="Value: 0",
                                           font=("Arial", 11, "bold"), fg="gold", bg="#0B5F3F")
        self.dealer_value_label.pack(pady=2)

        # Player area - WITH TWO HANDS
        player_frame = tk.LabelFrame(self.main_frame, text="PLAYER",
                                     font=("Arial", 11, "bold"),
                                     fg="white", bg="#0B5F3F", borderwidth=2)
        player_frame.pack(fill=tk.X, pady=4)

        hands_container = tk.Frame(player_frame, bg="#0B5F3F")
        hands_container.pack(pady=5, fill=tk.X)

        # Main hand
        left_hand_frame = tk.Frame(hands_container, bg="#0B5F3F")
        left_hand_frame.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)
        self.main_hand_label = tk.Label(left_hand_frame, text="MAIN HAND",
                                        font=("Arial", 9, "bold"), fg="gold", bg="#0B5F3F")
        self.main_hand_label.pack()
        self.player_cards_frame = tk.Frame(left_hand_frame, bg="#0B5F3F")
        self.player_cards_frame.pack(pady=5)
        self.player_value_label = tk.Label(left_hand_frame, text="Value: 0",
                                           font=("Arial", 11, "bold"), fg="gold", bg="#0B5F3F")
        self.player_value_label.pack(pady=2)

        # Split hand
        right_hand_frame = tk.Frame(hands_container, bg="#0B5F3F")
        right_hand_frame.pack(side=tk.RIGHT, expand=True, fill=tk.X, padx=10)
        self.split_hand_label = tk.Label(right_hand_frame, text="SPLIT HAND",
                                         font=("Arial", 9, "bold"), fg="silver", bg="#0B5F3F")
        self.split_hand_label.pack()
        self.split_cards_frame = tk.Frame(right_hand_frame, bg="#0B5F3F")
        self.split_cards_frame.pack(pady=5)
        self.split_value_label = tk.Label(right_hand_frame, text="Value: 0",
                                          font=("Arial", 11, "bold"), fg="silver", bg="#0B5F3F")
        self.split_value_label.pack(pady=2)

        # Active hand indicator
        self.active_hand_label = tk.Label(player_frame, text="",
                                          font=("Arial", 9, "bold"), fg="lightgreen", bg="#0B5F3F")
        self.active_hand_label.pack(pady=2)

        # Info frame
        info_frame = tk.Frame(self.root, bg="#0B5F3F")
        info_frame.pack(pady=6)
        info_font = font.Font(family="Arial", size=10, weight="bold")
        self.balance_label = tk.Label(info_frame, text="BALANCE: $2,500",
                                      font=info_font, fg="lightgreen", bg="#0B5F3F")
        self.balance_label.pack(side=tk.LEFT, padx=20)
        self.bet_label = tk.Label(info_frame, text="BET: $0",
                                  font=info_font, fg="gold", bg="#0B5F3F")
        self.bet_label.pack(side=tk.LEFT, padx=20)
        self.split_bet_label = tk.Label(info_frame, text="SPLIT BET: $0",
                                        font=info_font, fg="orange", bg="#0B5F3F")
        self.split_bet_label.pack(side=tk.LEFT, padx=20)

        self.message_label = tk.Label(self.root, text="Place your bet",
                                      font=("Arial", 9, "bold"), fg="yellow", bg="#0B5F3F")
        self.message_label.pack(pady=2)

        # Betting chips (PIN to bottom)
        chips_frame = tk.Frame(self.root, bg="#0B5F3F")
        tk.Label(chips_frame, text="Place Bet:", font=("Arial", 9, "bold"),
                 fg="white", bg="#0B5F3F").pack(side=tk.LEFT, padx=3)
        for bet_amount in [5, 25, 100]:
            btn = tk.Button(chips_frame, text=f"${bet_amount}", width=8,
                            command=lambda x=bet_amount: self.place_bet(x),
                            bg="#FFD700", fg="black", font=("Arial", 8, "bold"))
            btn.pack(side=tk.LEFT, padx=2)

        # Control buttons frame 1 (Game actions) (PIN to bottom)
        button_frame1 = tk.Frame(self.root, bg="#0B5F3F")
        button_font = font.Font(family="Arial", size=8, weight="bold")
        self.hit_button = tk.Button(button_frame1, text="HIT", width=12,
                                    command=self.hit, font=button_font,
                                    bg="#2E7D32", fg="white", state=tk.DISABLED)
        self.hit_button.grid(row=0, column=0, padx=3)
        self.stand_button = tk.Button(button_frame1, text="STAND", width=12,
                                      command=self.stand, font=button_font,
                                      bg="#D32F2F", fg="white", state=tk.DISABLED)
        self.stand_button.grid(row=0, column=1, padx=3)
        self.double_button = tk.Button(button_frame1, text="DOUBLE", width=12,
                                       command=self.double_down, font=button_font,
                                       bg="#1976D2", fg="white", state=tk.DISABLED)
        self.double_button.grid(row=0, column=2, padx=3)
        self.split_button = tk.Button(button_frame1, text="SPLIT", width=12,
                                      command=self.split, font=button_font,
                                      bg="#F57C00", fg="white", state=tk.DISABLED)
        self.split_button.grid(row=0, column=3, padx=3)
        self.switch_hand_button = tk.Button(button_frame1, text="SWITCH HAND", width=12,
                                            command=self.switch_active_hand, font=button_font,
                                            bg="#9C27B0", fg="white", state=tk.DISABLED)
        self.switch_hand_button.grid(row=0, column=4, padx=3)

        # Control buttons frame 2 (Bet confirmation) (PIN to bottom)
        button_frame2 = tk.Frame(self.root, bg="#0B5F3F")
        self.confirm_bet_button = tk.Button(button_frame2, text="CONFIRM BET", width=25,
                                            command=self.confirm_bet, font=button_font,
                                            bg="#FFD700", fg="black")
        self.confirm_bet_button.pack(side=tk.LEFT, padx=3)
        self.next_hand_button = tk.Button(button_frame2, text="NEXT HAND", width=25,
                                          command=self.next_hand, font=button_font,
                                          bg="#4CAF50", fg="white", state=tk.DISABLED)
        self.next_hand_button.pack(side=tk.LEFT, padx=3)

        # --- Pin bottom bars ---
        button_frame2.pack(side=tk.BOTTOM, fill=tk.X, pady=4)
        button_frame1.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 4))
        chips_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 4))

    def start_new_game(self):
        self.deck = Deck(self.num_decks)
        self.update_deck_label()
        self.betting_phase = True
        self.current_bet = 0
        self.split_bet = 0
        self.update_ui()
        print(f"🎰 New game started with {self.num_decks} deck(s)!")
        print(f" Total cards: {self.deck.size()}")

    def place_bet(self, amount):
        if self.betting_phase:
            if self.player.balance >= amount:
                self.current_bet += amount
                self.player.balance -= amount
                print(f"💰 Bet placed: ${amount} (Total: ${self.current_bet})")
                self.update_ui()
            else:
                messagebox.showerror("Insufficient Balance",
                                     f"You only have ${self.player.balance}")

    def confirm_bet(self):
        if self.current_bet == 0:
            messagebox.showwarning("No Bet", "Please place a bet first!")
            return
        print(f"\n🎴 Confirming bet: ${self.current_bet}")

        if self.deck.size() < 20:
            print(f"🔄 Reshuffling deck ({self.num_decks} decks)...")
            self.deck = Deck(self.num_decks)
            self.update_deck_label()

        self.player_hand.clear()
        self.dealer_hand.clear()
        self.split_hand = None
        self.active_hand = "main"
        self.split_bet = 0

        self.player_hand.add_card(self.deck.deal())
        self.dealer_hand.add_card(self.deck.deal())
        self.player_hand.add_card(self.deck.deal())
        self.dealer_hand.add_card(self.deck.deal())

        print(f"📊 Player hand: {[str(c) for c in self.player_hand.cards]} = {self.player_hand.value}")
        print(f"📊 Dealer hand: {[str(c) for c in self.dealer_hand.cards]} = {self.dealer_hand.value}")

        self.betting_phase = False
        self.game_active = True

        if self.dealer_hand.value == 21:
            print("🎰 Dealer has Blackjack!")
            self.reveal_dealer()
            self.calculate_results()
        else:
            self.enable_game_buttons()
            self.update_ui()

    def hit(self):
        if not self.game_active:
            return
        if self.active_hand == "main" or not self.split_hand:
            # Play main hand
            card = self.deck.deal()
            self.player_hand.add_card(card)
            print(f"🎴 Player hits (main): {card}  Hand: {self.player_hand.value}")
            if self.player_hand.value > 21:
                print("💥 BUST! Main hand went over 21")
                if self.split_hand:
                    self.active_hand = "split"
                    self.message_label.config(text="Main hand bust! Now playing split hand...")
                    if self.split_hand.value > 21:
                        self.finish_hand()
                else:
                    self.message_label.config(text="💥 BUST! You went over 21!")
                    self.finish_hand()
        else:
            # Play split hand
            card = self.deck.deal()
            self.split_hand.add_card(card)
            print(f"🎴 Player hits (split): {card}  Hand: {self.split_hand.value}")
            if self.split_hand.value > 21:
                print("💥 BUST! Split hand went over 21")
                self.message_label.config(text="💥 Split hand bust!")
                self.finish_hand()
        self.update_ui()

    def stand(self):
        print(f"🛑 Player stands on {self.active_hand} hand")
        if self.split_hand and self.active_hand == "main":
            self.active_hand = "split"
            self.message_label.config(text="Now playing split hand...")
            self.update_ui()
        else:
            self.dealer_plays()

    def double_down(self):
        if not self.game_active:
            return
        if self.active_hand == "main":
            if self.player.balance >= self.current_bet:
                self.player.balance -= self.current_bet
                self.current_bet *= 2
                card = self.deck.deal()
                self.player_hand.add_card(card)
                print(f"🔄 Player doubles down on main! New bet: ${self.current_bet}  Card: {card}")
                if self.player_hand.value > 21:
                    print("💥 BUST! Main hand after doubling")
                    if self.split_hand:
                        self.active_hand = "split"
                        self.message_label.config(text="Main hand bust! Now playing split hand...")
                    else:
                        self.message_label.config(text="💥 BUST! You went over 21!")
                        self.finish_hand()
                elif self.split_hand:
                    self.active_hand = "split"
                    self.message_label.config(text="Main hand done. Now playing split hand...")
                else:
                    self.dealer_plays()
        else:
            # Split hand double down
            if self.player.balance >= self.split_bet:
                self.player.balance -= self.split_bet
                self.split_bet *= 2
                card = self.deck.deal()
                self.split_hand.add_card(card)
                print(f"🔄 Player doubles down on split! New bet: ${self.split_bet}  Card: {card}")
                if self.split_hand.value > 21:
                    print("💥 BUST! Split hand after doubling")
                    self.finish_hand()
                else:
                    self.dealer_plays()
        self.update_ui()

    def split(self):
        if (len(self.player_hand.cards) == 2 and
            self.player_hand.cards[0].rank == self.player_hand.cards[1].rank and
            self.player.balance >= self.current_bet):

            self.player.balance -= self.current_bet
            self.split_bet = self.current_bet

            self.split_hand = Hand()
            second_card = self.player_hand.cards.pop()
            self.split_hand.add_card(second_card)

            # Recompute main hand
            self.player_hand.value = self.player_hand.cards[0].value
            self.player_hand.aces = 1 if self.player_hand.cards[0].rank == "A" else 0

            # Deal one more to each
            self.player_hand.add_card(self.deck.deal())
            self.split_hand.add_card(self.deck.deal())

            print(f"✂️ Split! Main hand: {self.player_hand.value}  Split hand: {self.split_hand.value}")

            self.switch_hand_button.config(state=tk.NORMAL)
            self.active_hand = "main"
            self.update_ui()

            # Quick 21 checks
            if self.player_hand.value == 21:
                print("Main hand has 21 after split!")
                if self.split_hand.value == 21:
                    print("Split hand also has 21! Both hands stand.")
                    self.dealer_plays()
                else:
                    self.active_hand = "split"
                    self.message_label.config(text="Main hand has 21! Now playing split hand...")
            elif self.split_hand.value == 21:
                print("Split hand has 21 after split!")
                self.message_label.config(text="Split hand has 21! Continue with main hand...")

    def switch_active_hand(self):
        if self.split_hand:
            self.active_hand = "split" if self.active_hand == "main" else "main"
            hand_type = "MAIN" if self.active_hand == "main" else "SPLIT"
            print(f"🔄 Switched to {hand_type} hand")
            self.update_ui()

    def dealer_plays(self):
        print("\n🤖 Dealer playing...")
        self.reveal_dealer()
        while self.dealer_hand.value < 17:
            self.dealer_hand.add_card(self.deck.deal())
            print(f"🎴 Dealer hits: {self.dealer_hand.cards[-1]}  Hand: {self.dealer_hand.value}")
        print(f"🛑 Dealer stands with {self.dealer_hand.value}\n")
        self.calculate_results()

    def reveal_dealer(self):
        self.update_ui()

    def finish_hand(self):
        """Called when a hand is finished (bust or complete)"""
        if self.split_hand:
            if self.active_hand == "main" and self.player_hand.value <= 21:
                return
            elif self.active_hand == "split" and self.split_hand.value <= 21:
                return

            if (self.player_hand.value > 21 or not self.player_hand.cards) and \
               (self.split_hand.value > 21 or not self.split_hand.cards):
                self.dealer_plays()
            else:
                self.active_hand = "split" if self.active_hand == "main" else "main"
                self.message_label.config(text=f"Now playing {self.active_hand} hand...")
                self.update_ui()
        else:
            self.dealer_plays()

    def calculate_results(self):
        self.game_active = False
        self.disable_game_buttons()
        self.switch_hand_button.config(state=tk.DISABLED)

        def get_result(hand, bet_amount):
            if not hand.cards:
                return "NO HAND", 0
            if hand.value > 21:
                return "LOSE ❌", -bet_amount
            elif self.dealer_hand.value > 21 or hand.value > self.dealer_hand.value:
                return "WIN 🎉", bet_amount * 2
            elif hand.value == self.dealer_hand.value:
                return "PUSH 🤝", bet_amount
            else:
                return "LOSE ❌", -bet_amount

        result1, payout1 = get_result(self.player_hand, self.current_bet)
        message = f"Main Hand: {result1}"
        self.player.balance += payout1
        print(f"💰 Main Hand: {result1}  Payout: {payout1}")

        if self.split_hand:
            result2, payout2 = get_result(self.split_hand, self.split_bet)
            message = f"Main: {result1}  Split: {result2}"
            self.player.balance += payout2
            print(f"💰 Split Hand: {result2}  Payout: {payout2}")

        self.message_label.config(text=message)
        self.next_hand_button.config(state=tk.NORMAL)
        self.update_ui()

        if self.player.balance == 0:
            messagebox.showinfo("Game Over", "You're out of chips! Game Over.")
            self.start_new_game()

    def next_hand(self):
        print("\n" + "="*60)
        print("Starting next hand...")
        print("="*60)
        self.betting_phase = True
        self.current_bet = 0
        self.split_bet = 0
        self.split_hand = None
        self.active_hand = "main"
        self.next_hand_button.config(state=tk.DISABLED)
        self.confirm_bet_button.config(state=tk.NORMAL)
        self.switch_hand_button.config(state=tk.DISABLED)
        self.message_label.config(text="Place your bet for the next hand")

        self.player_hand.clear()
        self.dealer_hand.clear()
        self.update_ui()

    def display_cards(self, hand, frame, hide_first=False):
        for widget in frame.winfo_children():
            widget.destroy()

        if not hand.cards:
            empty_label = tk.Label(frame, text="No cards", font=("Arial", 20),
                                   bg="#0B5F3F", fg="gray")
            empty_label.pack(side=tk.LEFT, padx=8)
            return

        for i, card in enumerate(hand.cards):
            if i == 0 and hide_first:
                if "back" in self.card_images and not self.use_text_cards:
                    card_label = tk.Label(frame, image=self.card_images["back"], bg="#0B5F3F")
                    card_label.image = self.card_images["back"]
                else:
                    card_label = tk.Label(frame, text="🂠", font=("Arial", 65),
                                          bg="#0B5F3F", fg="white")
            else:
                card_name = card.get_image_name()
                if card_name in self.card_images and not self.use_text_cards:
                    card_label = tk.Label(frame, image=self.card_images[card_name], bg="#0B5F3F")
                    card_label.image = self.card_images[card_name]
                else:
                    color = "red" if card.suit in ["Hearts", "Diamonds"] else "black"
                    card_label = tk.Label(frame, text=f"{card.rank}{suits[card.suit]}",
                                          font=("Arial", 45, "bold"),
                                          bg="#0B5F3F", fg=color)
            card_label.pack(side=tk.LEFT, padx=8)

    def update_ui(self):
        # Dealer display
        self.display_cards(self.dealer_hand, self.dealer_cards_frame,
                           hide_first=self.game_active)
        dealer_value = self.dealer_hand.value if not self.game_active else "?"
        self.dealer_value_label.config(text=f"Value: {dealer_value}")

        # Player main
        self.display_cards(self.player_hand, self.player_cards_frame)
        self.player_value_label.config(text=f"Value: {self.player_hand.value}")

        # Split hand
        if self.split_hand:
            self.display_cards(self.split_hand, self.split_cards_frame)
            self.split_value_label.config(text=f"Value: {self.split_hand.value}")
            self.split_hand_label.config(fg="gold" if self.active_hand == "split" else "silver")
            self.split_bet_label.config(text=f"SPLIT BET: ${self.split_bet}")
        else:
            for widget in self.split_cards_frame.winfo_children():
                widget.destroy()
            self.split_value_label.config(text="Value: 0")
            self.split_hand_label.config(fg="silver")
            self.split_bet_label.config(text="SPLIT BET: $0")

        # Active hand indicator
        self.main_hand_label.config(fg="gold")
        if self.split_hand:
            active_text = f"► ACTIVE: {self.active_hand.upper()} HAND ◄"
            # Different colors for MAIN vs SPLIT (optional tweak)
            if self.active_hand == "main":
                self.active_hand_label.config(text=active_text, fg="cyan")
            else:
                self.active_hand_label.config(text=active_text, fg="orange")
        else:
            self.active_hand_label.config(text="")

        # Info labels
        self.balance_label.config(text=f"BALANCE: ${self.player.balance}")
        self.bet_label.config(text=f"BET: ${self.current_bet}")
        self.update_deck_label()

    def update_deck_label(self):
        self.deck_label.config(text=f"Deck: {self.deck.size()} cards remaining")
        self.deck_count_label.config(text=f"Using: {self.num_decks} deck(s)")

    def enable_game_buttons(self):
        self.hit_button.config(state=tk.NORMAL)
        self.stand_button.config(state=tk.NORMAL)
        self.double_button.config(state=tk.NORMAL)
        self.confirm_bet_button.config(state=tk.DISABLED)

        if (len(self.player_hand.cards) == 2 and
            self.player_hand.cards[0].rank == self.player_hand.cards[1].rank and
            self.player.balance >= self.current_bet):
            self.split_button.config(state=tk.NORMAL)
        else:
            self.split_button.config(state=tk.DISABLED)

        if self.split_hand:
            self.switch_hand_button.config(state=tk.NORMAL)
        else:
            self.switch_hand_button.config(state=tk.DISABLED)

    def disable_game_buttons(self):
        self.hit_button.config(state=tk.DISABLED)
        self.stand_button.config(state=tk.DISABLED)
        self.double_button.config(state=tk.DISABLED)
        self.split_button.config(state=tk.DISABLED)
        # switch button handled separately

# -------------------------
# Main entry
# -------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = BlackjackGUI(root)
    root.mainloop()

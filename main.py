import tkinter as tk
from tkinter import ttk, messagebox
import random
import math

class TradingSimulator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Trading Simulator")
        self.geometry("1400x900")
        
        # Configure layout (3 columns now)
        self.columnconfigure(0, weight=0, minsize=370)
        self.columnconfigure(1, weight=0, minsize=370)
        self.columnconfigure(2, weight=1)
        self.rowconfigure(0, weight=1)
        
        # --- Left Panel ---
        self.left_frame = ttk.Frame(self)
        self.left_frame.grid(row=0, column=0, sticky="nswe", padx=10, pady=10)
        self.left_frame.rowconfigure(3, weight=1) # Allow tree summary to expand
        
        # Settings
        self.input_frame = ttk.LabelFrame(self.left_frame, text="Settings")
        self.input_frame.grid(row=0, column=0, sticky="we")
        
        self.balance_var = tk.StringVar(value="100.0")
        self.risk_var = tk.StringVar(value="100.0")
        self.reward_var = tk.StringVar(value="2.0")
        self.win_rate_var = tk.StringVar(value="100.0")
        self.trades_var = tk.StringVar(value="1")
        
        self.create_input_row("Starting Balance ($) [1-1M]:", self.balance_var)
        self.create_input_row("Risk per trade (%) [1-100]:", self.risk_var)
        self.create_input_row("Risk:Reward (1:X) [0.1-10.0]:", self.reward_var)
        self.create_input_row("Win rate (%) [1-100]:", self.win_rate_var)
        self.create_input_row("Number of trades [1-240]:", self.trades_var)
        
        self.sim_btn = ttk.Button(self.input_frame, text="Simulate", command=self.run_simulation)
        self.sim_btn.pack(pady=15)
        # Expected Value
        self.ev_frame = ttk.LabelFrame(self.left_frame, text="Expected Value (All Possible Routes)")
        self.ev_frame.grid(row=1, column=0, sticky="we", pady=(10,0))
        
        self.ev_text = tk.Text(self.ev_frame, height=13, width=40)
        self.ev_text.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)

        # Bottom Summary List
        self.summary_frame = ttk.LabelFrame(self.left_frame, text="Tree Combined Outcomes")
        self.summary_frame.grid(row=2, column=0, sticky="nswe", pady=(10,0))
        
        self.summary_text = tk.Text(self.summary_frame, width=40)
        self.summary_text.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)

        # --- Middle Panel (New) ---
        self.mid_frame = ttk.Frame(self)
        self.mid_frame.grid(row=0, column=1, sticky="nswe", padx=10, pady=10)
        self.mid_frame.rowconfigure(0, weight=1)
        
        self.milestone_frame = ttk.LabelFrame(self.mid_frame, text="Goal Milestones (Minimum Wins Needed)")
        self.milestone_frame.grid(row=0, column=0, sticky="nswe")
        
        self.milestone_text = tk.Text(self.milestone_frame, width=40)
        self.milestone_text.pack(padx=5, pady=5, fill=tk.BOTH, expand=True)

        # --- Right Panel ---
        self.right_frame = ttk.LabelFrame(self, text="Probability Tree (Trades <= 5)")
        self.right_frame.grid(row=0, column=2, sticky="nswe", padx=10, pady=10)
        
        self.right_frame.columnconfigure(0, weight=1)
        self.right_frame.rowconfigure(0, weight=1)
        
        self.v_scrollbar = ttk.Scrollbar(self.right_frame, orient=tk.VERTICAL)
        self.v_scrollbar.grid(row=0, column=1, sticky="ns")
        
        self.h_scrollbar = ttk.Scrollbar(self.right_frame, orient=tk.HORIZONTAL)
        self.h_scrollbar.grid(row=1, column=0, sticky="we")
        
        self.canvas = tk.Canvas(self.right_frame, bg="white", borderwidth=0, highlightthickness=0,
                                xscrollcommand=self.h_scrollbar.set,
                                yscrollcommand=self.v_scrollbar.set)
        self.canvas.grid(row=0, column=0, sticky="nswe")
        
        self.v_scrollbar.config(command=self.canvas.yview)
        self.h_scrollbar.config(command=self.canvas.xview)
        
    def create_input_row(self, label_text, var):
        frame = ttk.Frame(self.input_frame)
        frame.pack(fill=tk.X, pady=5, padx=10)
        ttk.Label(frame, text=label_text).pack(side=tk.TOP, anchor="w")
        ttk.Entry(frame, textvariable=var, font=("Arial", 11)).pack(side=tk.TOP, fill=tk.X)
        
    def run_simulation(self):
        try:
            balance = float(self.balance_var.get())
            risk_pct = float(self.risk_var.get())
            reward_ratio = float(self.reward_var.get())
            win_rate = float(self.win_rate_var.get())
            trades = int(self.trades_var.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values.")
            return
            
        # Range validations
        if not (1 <= balance <= 1000000):
            messagebox.showerror("Error", "Starting balance must be 1 - 1,000,000.")
            return
        if not (1 <= risk_pct <= 100):
            messagebox.showerror("Error", "Risk% per trade must be 1 - 100.")
            return
        if not (0.1 <= reward_ratio <= 10.0):
            messagebox.showerror("Error", "Risk:Reward must be 0.1 - 10.0.")
            return
        if not (1 <= win_rate <= 100):
            messagebox.showerror("Error", "Win rate% must be 1 - 100.")
            return
        if not (1 <= trades <= 240):
            messagebox.showerror("Error", "Number of trades must be 1 - 240.")
            return
            
        # Clear previous outputs
        self.ev_text.delete(1.0, tk.END)
        self.milestone_text.delete(1.0, tk.END)
        self.summary_text.delete(1.0, tk.END)
        self.canvas.delete("all")
        
        # 1. Expected Value & Probability Summary
        outcomes = []
        for w in range(trades + 1):
            losses = trades - w
            b = balance * ((1 + (risk_pct/100)*reward_ratio)**w) * ((1 - risk_pct/100)**losses)
            p = math.comb(trades, w) * ((win_rate/100)**w) * ((1 - win_rate/100)**losses)
            outcomes.append({"wins": w, "balance": b, "prob": p})
        
        # Calculate Expected Value
        expected_balance = sum(item["balance"] * item["prob"] for item in outcomes)
        expected_net = expected_balance - balance
        expected_roi = (expected_balance / balance) * 100 - 100 if balance != 0 else 0
        
        # Calculate Outlier-Adjusted Expected Value
        # We'll trim the extreme outcomes (e.g. cumulative top 5% and bottom 5% of probabilities)
        # First sort by balance to arrange from worst to best
        sorted_outcomes = sorted(outcomes, key=lambda x: x["balance"])
        
        lower_bound_p = 0.05
        upper_bound_p = 0.95
        
        adjusted_outcomes = []
        cumulative_p = 0.0
        
        for item in sorted_outcomes:
            p = item["prob"]
            # Check if this item falls within our middle 90%
            if cumulative_p + p > lower_bound_p and cumulative_p < upper_bound_p:
                # Calculate how much of this probability mass falls inside our bounds
                start_p = max(cumulative_p, lower_bound_p)
                end_p = min(cumulative_p + p, upper_bound_p)
                included_p = end_p - start_p
                
                if included_p > 0:
                    adjusted_outcomes.append({"balance": item["balance"], "prob": included_p})
            
            cumulative_p += p
            
        # Re-weight the probabilities so they sum to 1.0 (since we removed 10% of the mass)
        total_remaining_p = sum(item["prob"] for item in adjusted_outcomes)
        
        if total_remaining_p > 0:
            adj_expected_balance = sum(item["balance"] * (item["prob"] / total_remaining_p) for item in adjusted_outcomes)
            adj_expected_net = adj_expected_balance - balance
        else:
            # Fallback if somehow all probabilities were filtered out
            adj_expected_balance = expected_balance
            adj_expected_net = expected_net
            
        self.ev_text.insert(tk.END, f"Full Expected Balance: ${expected_balance:,.2f}\n")
        self.ev_text.insert(tk.END, f"Full Expected Net Profit: ${expected_net:,.2f}\n")
        self.ev_text.insert(tk.END, f"Full Expected ROI: {expected_roi:,.2f}%\n")
        self.ev_text.insert(tk.END, "-"*25 + "\n")
        self.ev_text.insert(tk.END, f"Adjusted Expected Bal (Mid 90%): ${adj_expected_balance:,.2f}\n")
        self.ev_text.insert(tk.END, f"Adjusted Expected Net (Mid 90%): ${adj_expected_net:,.2f}\n")
        self.ev_text.insert(tk.END, "-"*25 + "\n")
        
        # Find most likely outcome
        most_likely = max(outcomes, key=lambda x: x["prob"])
        
        adjacent_plus_one = next((x for x in outcomes if x["wins"] == most_likely["wins"] + 1), None)
        adjacent_minus_one = next((x for x in outcomes if x["wins"] == most_likely["wins"] - 1), None)
        
        self.ev_text.insert(tk.END, f"Most Likely Outcome ({most_likely['wins']}W/{trades-most_likely['wins']}L):\n")
        self.ev_text.insert(tk.END, f"  Balance: ${most_likely['balance']:,.2f}  |  Prob: {most_likely['prob']*100:,.2f}%\n\n")
        
        if adjacent_plus_one:
            self.ev_text.insert(tk.END, f"Better Outcome (+1W) ({adjacent_plus_one['wins']}W/{trades-adjacent_plus_one['wins']}L):\n")
            self.ev_text.insert(tk.END, f"  Balance: ${adjacent_plus_one['balance']:,.2f}  |  Prob: {adjacent_plus_one['prob']*100:,.2f}%\n\n")
            
        if adjacent_minus_one:
            self.ev_text.insert(tk.END, f"Worse Outcome (-1W) ({adjacent_minus_one['wins']}W/{trades-adjacent_minus_one['wins']}L):\n")
            self.ev_text.insert(tk.END, f"  Balance: ${adjacent_minus_one['balance']:,.2f}  |  Prob: {adjacent_minus_one['prob']*100:,.2f}%\n")
        
        if expected_net > 0:
            self.ev_text.config(fg="green")
        elif expected_net < 0:
            self.ev_text.config(fg="red")
        else:
            self.ev_text.config(fg="black")

        # 2. Goal Milestones Calculation
        targets = [
            ("Break Even", balance),
            ("200% Account ($" + f"{balance*2:,.2f})", balance * 2),
            ("500% Account ($" + f"{balance*5:,.2f})", balance * 5),
            ("1k% Account ($" + f"{balance*10:,.2f})", balance * 10),
            ("10k% Account ($" + f"{balance*100:,.2f})", balance * 100)
        ]
        
        self.milestone_text.insert(tk.END, f"Targets based on {trades} total trades:\n")
        self.milestone_text.insert(tk.END, "-"*35 + "\n\n")
        
        for name, target_val in targets:
            wins_needed = None
            # Find minimum wins in outcomes that meet the target
            # Outcomes is sorted by wins in the loop above? No, it's just w in range(trades + 1)
            # Let's find the first one where balance >= target
            for item in sorted(outcomes, key=lambda x: x["wins"]):
                if item["balance"] >= target_val:
                    wins_needed = item["wins"]
                    break
            
            if wins_needed is not None:
                prob_of_success = sum(item["prob"] for item in outcomes if item["wins"] >= wins_needed)
                self.milestone_text.insert(tk.END, f"{name}:\n")
                self.milestone_text.insert(tk.END, f"  Wins Needed: {wins_needed}W / {trades-wins_needed}L\n")
                self.milestone_text.insert(tk.END, f"  Prob. to Hit or Beat: {prob_of_success*100:,.4f}%\n\n")
            else:
                self.milestone_text.insert(tk.END, f"{name}:\n")
                self.milestone_text.insert(tk.END, f"  IMPOSSIBLE with {trades} trades.\n\n")

        self.summary_text.insert(tk.END, f"--- Possible Ending Balances ---\n\n")
        # Sort by balance descending
        outcomes.sort(key=lambda x: x["balance"], reverse=True)
        for item in outcomes:
            self.summary_text.insert(tk.END, f"${item['balance']:,.2f}\n")
            self.summary_text.insert(tk.END, f"Probability: {item['prob']*100:,.2f}% ({item['wins']}W/{trades-item['wins']}L)\n")
            #self.summary_text.insert(tk.END, "-"*240 + "\n")
            
        # 3. Decision Tree Generation
        if trades <= 5:
            # Draw tree
            self.update_idletasks() # Ensure dimensions are updated
            
            max_nodes = 2 ** trades
            width_per_node = 110
            height_per_level = 120
            padding_x = 50
            padding_y = 50
            
            # Calculate total width just based on node width to ensure enough space
            min_width = max_nodes * width_per_node + padding_x * 2
            
            total_width = max(self.canvas.winfo_width(), min_width)
            total_height = max(self.canvas.winfo_height(), trades * height_per_level + padding_y * 2)
            
            self.canvas.config(scrollregion=(0, 0, total_width, total_height))
            
            # dx is initialized mathematically to ensure leaves never overlap
            dx_initial = (total_width - 2 * padding_x) / 4
            self.draw_tree(total_width / 2, padding_y, dx_initial, height_per_level, balance, 1.0, trades, win_rate, risk_pct, reward_ratio)
        else:
            self.canvas.create_text(50, 50, text=f"Tree visualizer disabled for > 5 trades (You selected {trades}).\nThe screen would show {2**trades} nodes!", anchor="nw", font=("Arial", 14), fill="gray")

    def draw_tree(self, x, y, dx, dy, balance, prob, depth, win_rate, risk_pct, reward_ratio):
        # Draw the node's text
        text = f"${balance:,.2f}\n{prob*100:,.1f}%"
        self.canvas.create_text(x, y, text=text, justify=tk.CENTER, font=("Arial", 9, "bold"))
        
        # If we have not hit the bottom of the tree, branch out
        if depth > 0:
            risk_amount = balance * (risk_pct / 100.0)
            
            # Calculations for left branch (Loss)
            loss_b = balance - risk_amount
            loss_prob = prob * (1 - win_rate / 100.0)
            
            # Calculations for right branch (Win)
            win_b = balance + (risk_amount * reward_ratio)
            win_prob = prob * (win_rate / 100.0)
            
            next_dy = dy
            next_dx = dx / 2 # Halve horizontal distance for each level down
            
            offset_y = 20 # Offset to draw connecting lines from under the text
            
            # Left child (Loss) - red path
            self.canvas.create_line(x - 5, y + offset_y, x - dx, y + next_dy - offset_y, fill="red", arrow=tk.LAST)
            self.draw_tree(x - dx, y + next_dy, next_dx, next_dy, loss_b, loss_prob, depth - 1, win_rate, risk_pct, reward_ratio)
            
            # Right child (Win) - green path
            self.canvas.create_line(x + 5, y + offset_y, x + dx, y + next_dy - offset_y, fill="green", arrow=tk.LAST)
            self.draw_tree(x + dx, y + next_dy, next_dx, next_dy, win_b, win_prob, depth - 1, win_rate, risk_pct, reward_ratio)

if __name__ == "__main__":
    app = TradingSimulator()
    app.mainloop()

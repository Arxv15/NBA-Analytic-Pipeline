import matplotlib.pyplot as plt

def plot(stat, line, category, opponent):
    print("Plotting graph...")
    colors = ['green' if _ > line else 'red' if _ < line else 'grey' for _ in stat]
    plt.figure(figsize=(12, 6))
    plt.bar(opponent, stat, color=colors)
    plt.xlabel("Games")
    plt.ylabel(category)
    plt.title(f"{category} per Game")
    plt.axhline(y=line, color='black', linestyle='--', label=f"Betting Line ({line})")
    plt.legend()
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()



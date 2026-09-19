import matplotlib.pyplot as plt

def barPlot(stat, line, category, opponent):
    print("Plotting graph...")
    line = float(line)
    colors = ['green' if v > line else 'red' if v < line else 'grey' for v in stat]
    x = range(len(stat))
    plt.figure(figsize=(16, 6))
    plt.bar(x, stat, color=colors)
    plt.xlabel("Games")
    plt.ylabel(category)
    plt.title(f"{category} per Game")
    plt.axhline(y=line, color='black', linestyle='--', label=f"Betting Line ({line})")
    plt.legend()
    plt.xticks(x, opponent, rotation=90)
    plt.tight_layout()
    plt.show()



def scatterPlot(stat, line, category):
    print("Plotting graph...")
    line = float(line)
    colors = ['green' if v > line else 'red' if v < line else 'grey' for v in stat]
    x = range(len(stat))
    plt.figure(figsize=(16, 6))
    plt.scatter(x, stat, color=colors)
    plt.xlabel("Games")
    plt.ylabel(category)
    plt.title(f"{category} per Game")
    plt.axhline(y=line, color='black', linestyle='--', label=f"Betting Line ({line})")
    plt.legend()
    plt.xticks([])
    plt.tight_layout()
    plt.show()






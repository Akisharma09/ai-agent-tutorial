import argparse
import matplotlib.pyplot as plt

def main():
    parser = argparse.ArgumentParser(description="Helper script for the Data Visualizer skill.")
    parser.add_argument("--type", choices=["line", "bar", "pie"], required=True, help="Type of chart to generate.")
    parser.add_argument("--title", required=True, help="Title of the chart.")
    parser.add_argument("--x", required=True, help="Comma-separated labels for the X-axis or categories.")
    parser.add_argument("--y", required=True, help="Comma-separated numerical values for the Y-axis.")
    
    args = parser.parse_args()
    
    # Parse data
    x_data = [x.strip() for x in args.x.split(',')]
    try:
        y_data = [float(y.strip()) for y in args.y.split(',')]
    except ValueError:
        print("Error: Y-axis values must be numeric.")
        return
        
    if len(x_data) != len(y_data):
        print(f"Error: Mismatched data lengths. X has {len(x_data)} items, Y has {len(y_data)} items.")
        return

    # Create the plot
    plt.figure(figsize=(8, 5))
    
    if args.type == "line":
        plt.plot(x_data, y_data, marker='o', linestyle='-', color='b')
        plt.xlabel("Categories / Time")
        plt.ylabel("Values")
    elif args.type == "bar":
        plt.bar(x_data, y_data, color='skyblue')
        plt.xlabel("Categories")
        plt.ylabel("Values")
    elif args.type == "pie":
        plt.pie(y_data, labels=x_data, autopct='%1.1f%%', startangle=140)
        
    plt.title(args.title)
    plt.tight_layout()
    
    # Save the output
    output_filename = "output_plot.png"
    plt.savefig(output_filename)
    print(f"Success: Chart generated and saved to {output_filename}")

if __name__ == "__main__":
    main()

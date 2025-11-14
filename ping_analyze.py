"""
Name: Thao Nguyen 
Case Network ID: ttn60
The filename: ping_analyze.py
Date created: Nov 13, 2025
Description: Script to analyse ping results, doing the following:
    Compare avg RTT on the weekend (batch 1) vs the weekday (batch 2)
    Compare average packet loss rates between the 2 batches
    Plot RTT against site rank and see if there's any correlation
"""
import os
import csv
import matplotlib.pyplot as plt
import numpy as np

# Compare avg RTT and packet loss rates on the weekend (batch 1) vs the weekday (batch 2)
def ping_stats(dir_path):
    sum_rtt = 0
    sum_pkt_loss = 0
    # Weekend
    for filename in os.listdir(dir_path):
        filepath = os.path.join(dir_path, filename)
        with open(filepath) as f:
            lines = f.readlines();
            for line in lines:
                if "rtt min/avg/max/mdev" in line:
                    parts = line.split('/')
                    avg_rtt = float(parts[4])
                    sum_rtt += avg_rtt
                if "% packet loss" in line:
                    parts = line.split(',')
                    for part in parts:
                        if "% packet loss" in part:
                            parts_pkt = part.split('%')
                            pkt_loss = float(parts_pkt[0])
                            sum_pkt_loss += pkt_loss
    avg_rtt = sum_rtt/500
    avg_pkt_loss = sum_pkt_loss/500
    return avg_rtt, avg_pkt_loss

avg_rtt_weekend, avg_pkt_loss_weekend = ping_stats("./results-Nov2/ping_v4")
avg_rtt_weekday, avg_pkt_loss_weekday = ping_stats("./results-Nov6/ping_v4")

print(avg_rtt_weekday, avg_rtt_weekend, avg_pkt_loss_weekday, avg_pkt_loss_weekend)

# Plot RTT against site rank and see if there's any correlation
def get_site_ranks():
    site_ranks = {}
    with open('sites.csv', 'r') as f:
        reader = csv.reader(f)
        for row in reader:
            hostname = row[0]
            rank = int(row[1])
            site_ranks[hostname] = rank
    return site_ranks

def extract_rtt_by_site(dir_path, site_ranks):
    site_rtts = {}
    
    for filename in os.listdir(dir_path):
        filepath = os.path.join(dir_path, filename)
        # Extract hostname from filename (assuming format like 'ping_hostname.txt')
        hostname = filename.replace('ping_', '').replace('.txt', '')
        
        with open(filepath) as f:
            lines = f.readlines()
            for line in lines:
                if "rtt min/avg/max/mdev" in line:
                    parts = line.split('/')
                    avg_rtt = float(parts[4])
                    if hostname in site_ranks:
                        site_rtts[hostname] = {
                            'rtt': avg_rtt,
                            'rank': site_ranks[hostname]
                        }
                    break
    return site_rtts

def plot_rtt_vs_rank():
    site_ranks = get_site_ranks()
    
    # Get RTT data for both batches
    weekend_data = extract_rtt_by_site("./results-Nov2/ping_v4", site_ranks)
    weekday_data = extract_rtt_by_site("./results-Nov6/ping_v4", site_ranks)
    
    # Prepare data for plotting
    weekend_ranks = [data['rank'] for data in weekend_data.values()]
    weekend_rtts = [data['rtt'] for data in weekend_data.values()]
    
    weekday_ranks = [data['rank'] for data in weekday_data.values()]
    weekday_rtts = [data['rtt'] for data in weekday_data.values()]
    
    # Create the plot
    plt.figure(figsize=(12, 8))
    
    # Scatter plots
    plt.scatter(weekend_ranks, weekend_rtts, alpha=0.6, label='Weekend', color='blue')
    plt.scatter(weekday_ranks, weekday_rtts, alpha=0.6, label='Weekday', color='red')
    
    # Calculate and plot trend lines
    if weekend_ranks:
        z_weekend = np.polyfit(weekend_ranks, weekend_rtts, 1)
        p_weekend = np.poly1d(z_weekend)
        plt.plot(weekend_ranks, p_weekend(weekend_ranks), "b--", alpha=0.8)
    
    if weekday_ranks:
        z_weekday = np.polyfit(weekday_ranks, weekday_rtts, 1)
        p_weekday = np.poly1d(z_weekday)
        plt.plot(weekday_ranks, p_weekday(weekday_ranks), "r--", alpha=0.8)
    
    plt.xlabel('Site Rank')
    plt.ylabel('Average RTT (ms)')
    plt.title('RTT vs Site Rank: Weekend vs Weekday')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Calculate correlation coefficients
    if weekend_ranks:
        corr_weekend = np.corrcoef(weekend_ranks, weekend_rtts)[0, 1]
        print(f"Weekend correlation coefficient: {corr_weekend:.3f}")
    
    if weekday_ranks:
        corr_weekday = np.corrcoef(weekday_ranks, weekday_rtts)[0, 1]
        print(f"Weekday correlation coefficient: {corr_weekday:.3f}")
    
    plt.tight_layout()
    plt.show()

# Run the plotting function
plot_rtt_vs_rank()


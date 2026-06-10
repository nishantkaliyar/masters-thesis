import os
import sys
import math
import random
import traci

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please declare environment variable 'SUMO_HOME'")

SUMO_CMD = ["sumo", "-c", "sim.sumocfg", "--step-length", "1.0"] 
COMM_RANGE = 150.0  
SELFISH_PROBABILITY = float(sys.argv[1]) if len(sys.argv) > 1 else 0.30
node_data = {}

total_packets_generated = 0
total_packets_delivered = 0
packets_lost_despawn = 0
packets_lost_ttl = 0
packets_dropped_by_selfish = 0
total_delay_steps = 0

def calculate_distance(pos1, pos2):
    return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

def initialize_new_vehicles(vehicle_ids):
    for vid in vehicle_ids:
        if vid not in node_data:
            node_data[vid] = {
                "is_selfish": random.random() < SELFISH_PROBABILITY, 
                "credits": 50  # Start with 50 virtual credits
            }

def get_neighbors(source_vid, all_vehicles):
    neighbors = []
    source_pos = traci.vehicle.getPosition(source_vid)
    for vid in all_vehicles:
        if vid != source_vid:
            if calculate_distance(source_pos, traci.vehicle.getPosition(vid)) <= COMM_RANGE:
                neighbors.append(vid)
    return neighbors

def run_simulation():
    global total_packets_generated, total_packets_delivered, packets_dropped_by_selfish
    global packets_lost_despawn, packets_lost_ttl, total_delay_steps
    traci.start(SUMO_CMD)
    packet_current_node = None
    packet_previous_node = None
    step = 0
    
    while traci.simulation.getMinExpectedNumber() > 0:
        traci.simulationStep()
        active_vehicles = traci.vehicle.getIDList()
        initialize_new_vehicles(active_vehicles)
        
        if packet_current_node is not None and packet_current_node not in active_vehicles:
            packets_lost_despawn += 1
            packet_current_node = None
        
        if packet_current_node is None and len(active_vehicles) >= 2:
            packet_source = random.choice(active_vehicles)
            packet_destination = random.choice(active_vehicles)
            while packet_destination == packet_source:
                packet_destination = random.choice(active_vehicles)
            packet_current_node = packet_source
            packet_previous_node = None
            packet_start_step = step
            total_packets_generated += 1
            print(f"\n[!] PKT {total_packets_generated} | Dest: {packet_destination} | Protocol: FCIM (Virtual Economy)")

        if packet_current_node and packet_current_node in active_vehicles:
            # --- VIRTUAL ECONOMY LOGIC ---
            # A selfish node will only drop the packet if it is "rich" enough (credits > 20).
            # If a selfish node is poor, it MUST cooperate to earn money back.
            if node_data[packet_current_node]["is_selfish"] and packet_current_node != packet_source:
                if node_data[packet_current_node]["credits"] > 20:
                    node_data[packet_current_node]["credits"] -= 10  # Penalty for dropping
                    packets_dropped_by_selfish += 1
                    packet_current_node = None
                    continue
            
            if packet_destination not in active_vehicles:
                packets_lost_despawn += 1
                packet_current_node = None
                continue
                
            if (step - packet_start_step) > 30:
                packets_lost_ttl += 1
                packet_current_node = None
                continue

            if packet_current_node == packet_destination:
                total_packets_delivered += 1
                total_delay_steps += (step - packet_start_step)
                packet_current_node = None
            else:
                neighbors = get_neighbors(packet_current_node, active_vehicles)
                if neighbors:
                    # In a virtual economy, all nodes are technically "willing" to receive packets 
                    # because they want to earn credits on the next hop.
                    valid_neighbors = list(neighbors)
                    if packet_previous_node in valid_neighbors:
                        valid_neighbors.remove(packet_previous_node)
                    
                    if valid_neighbors:
                        dest_pos = traci.vehicle.getPosition(packet_destination)
                        next_hop = min(valid_neighbors, key=lambda n: calculate_distance(traci.vehicle.getPosition(n), dest_pos))
                        
                        # Reward the relay node with 5 virtual credits for its service
                        node_data[packet_current_node]["credits"] += 5

                        packet_previous_node = packet_current_node
                        packet_current_node = next_hop
        step += 1
    traci.close()
    
    print("\n" + "="*45)
    print("   SIMULATION COMPLETE: FCIM (VIRTUAL ECONOMY)")
    print("="*45)
    print(f"Dropped by Selfish Nodes:  {packets_dropped_by_selfish}")
    valid_packets = total_packets_generated - packets_lost_despawn
    pdr = (total_packets_delivered / valid_packets) * 100 if valid_packets > 0 else 0
    avg_delay = total_delay_steps / total_packets_delivered if total_packets_delivered > 0 else 0
    print(f"True Packet Delivery Ratio:{pdr:.2f}%")
    print(f"Average Delivery Delay:    {avg_delay:.2f} seconds")
    print("="*45)

if __name__ == "__main__":
    run_simulation()
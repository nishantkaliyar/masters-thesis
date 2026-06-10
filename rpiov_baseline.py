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

# ===========================================================
# RP-IoV BASELINE — Node Weight Routing
# Node Weight (NW) per thesis:
#   NW = c1*(1/D_rel) + c2*(1/S_rel) + c3*N + c4*reputation
# D_rel = relative dist from mean of neighbors (stability)
# S_rel = relative speed difference (link duration)
# N     = number of neighbors (connectivity)
# reputation = trust score (0..1)
# ===========================================================
SUMO_CMD = ["sumo", "-c", "sim.sumocfg", "--step-length", "1.0"]
COMM_RANGE = 150.0
SELFISH_PROBABILITY = float(sys.argv[1]) if len(sys.argv) > 1 else 0.30

# Node weight coefficients (sum = 1.0)
C_CONNECTIVITY = 0.40   # N  — most important per RP-IoV thesis
C_REPUTATION   = 0.30   # reputation
C_SPEED        = 0.20   # link stability (inverse relative speed)
C_PROXIMITY    = 0.10   # proximity to destination (minor tiebreaker)

node_data = {}

total_packets_generated = 0
total_packets_delivered = 0
packets_lost_despawn = 0
packets_lost_ttl = 0
total_delay_steps = 0

def calculate_distance(pos1, pos2):
    return math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)

def initialize_new_vehicles(vehicle_ids):
    for vid in vehicle_ids:
        if vid not in node_data:
            is_selfish = random.random() < SELFISH_PROBABILITY
            node_data[vid] = {"is_selfish": is_selfish, "reputation": 1.0}

def get_neighbors(source_vid, all_vehicles):
    neighbors = []
    source_pos = traci.vehicle.getPosition(source_vid)
    for vid in all_vehicles:
        if vid != source_vid:
            target_pos = traci.vehicle.getPosition(vid)
            distance = calculate_distance(source_pos, target_pos)
            if distance <= COMM_RANGE:
                neighbors.append(vid)
    return neighbors

def node_weight(candidate, current_node, dest_pos, all_vehicles):
    """
    Compute RP-IoV node weight for a candidate relay node.
    Higher weight = better relay choice.
    """
    cand_pos = traci.vehicle.getPosition(candidate)

    # --- Connectivity (N): number of neighbors candidate can reach ---
    cand_neighbors = get_neighbors(candidate, all_vehicles)
    N = len(cand_neighbors)
    connectivity = min(N / 20.0, 1.0)  # normalise; 20 neighbours ≈ expected max

    # --- Link stability (S_rel): lower relative speed = longer link duration ---
    speed_cur  = traci.vehicle.getSpeed(current_node)
    speed_cand = traci.vehicle.getSpeed(candidate)
    s_rel = abs(speed_cur - speed_cand)
    # map to 0-1 where 1 = identical speed (most stable)
    stability = 1.0 / (1.0 + s_rel)

    # --- Reputation ---
    reputation = node_data[candidate]["reputation"]

    # --- Proximity to destination (minor tiebreaker) ---
    dist_to_dest = calculate_distance(cand_pos, dest_pos)
    proximity = max(0.0, 1.0 - dist_to_dest / (COMM_RANGE * 2))

    NW = (C_CONNECTIVITY * connectivity +
          C_REPUTATION   * reputation   +
          C_SPEED        * stability    +
          C_PROXIMITY    * proximity)

    return NW

def run_simulation():
    global total_packets_generated, total_packets_delivered
    global packets_lost_despawn, packets_lost_ttl, total_delay_steps

    traci.start(SUMO_CMD)

    packet_source = None
    packet_destination = None
    packet_current_node = None
    packet_previous_node = None
    packet_start_step = 0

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
            print(f"\n[!] PKT {total_packets_generated} | Dest: {packet_destination} | Protocol: RP-IoV (Node Weight)")

        if packet_current_node and packet_current_node in active_vehicles:

            if packet_destination not in active_vehicles:
                packets_lost_despawn += 1
                packet_current_node = None
                continue

            if (step - packet_start_step) > 30:
                packets_lost_ttl += 1
                packet_current_node = None
                continue

            if packet_current_node == packet_destination:
                delay = step - packet_start_step
                total_packets_delivered += 1
                total_delay_steps += delay
                # reward cooperative relay
                node_data[packet_current_node]["reputation"] = min(
                    1.0, node_data[packet_current_node]["reputation"] + 0.05)
                packet_current_node = None

            else:
                neighbors = get_neighbors(packet_current_node, active_vehicles)

                if neighbors:
                    # Filter: skip selfish nodes (identified by cluster monitoring in RP-IoV)
                    # and skip previous hop to avoid ping-pong
                    willing = [n for n in neighbors
                               if not node_data[n]["is_selfish"]
                               and n != packet_previous_node]

                    if willing:
                        dest_pos = traci.vehicle.getPosition(packet_destination)

                        # === RP-IoV NODE WEIGHT SELECTION ===
                        next_hop = max(
                            willing,
                            key=lambda n: node_weight(
                                n, packet_current_node, dest_pos, active_vehicles)
                        )

                        # Update reputation for successful forwarding
                        node_data[packet_current_node]["reputation"] = min(
                            1.0, node_data[packet_current_node]["reputation"] + 0.05)

                        packet_previous_node = packet_current_node
                        packet_current_node = next_hop

        step += 1
    traci.close()

    print("\n" + "="*45)
    print("   SIMULATION COMPLETE: RP-IoV (NODE WEIGHT)")
    print("="*45)
    print(f"Total Packets Generated:   {total_packets_generated}")
    print(f"Dropped (Map Artifacts):   {packets_lost_despawn} (Excluded from PDR)")
    print(f"Dropped (Routing/TTL):     {packets_lost_ttl}")
    print(f"Total Packets Delivered:   {total_packets_delivered}")
    valid_packets = total_packets_generated - packets_lost_despawn
    if valid_packets > 0:
        pdr = (total_packets_delivered / valid_packets) * 100
        print(f"True Packet Delivery Ratio:{pdr:.2f}%")
    if total_packets_delivered > 0:
        avg_delay = total_delay_steps / total_packets_delivered
        print(f"Average Delivery Delay:    {avg_delay:.2f} seconds")
    print("="*45)

if __name__ == "__main__":
    run_simulation()

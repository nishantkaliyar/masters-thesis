# ===========================================================
# IMPROVED DQN VANET ROUTING MODEL
# ===========================================================

import os
import sys
import math
import random
import traci
import numpy as np
from dqn_agent import RLAgent

# ===========================================================
# SUMO SETUP
# ===========================================================
if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("Please declare environment variable 'SUMO_HOME'")

# ===========================================================
# CONFIGURATION
# ===========================================================
SUMO_CMD = [
    "sumo",
    "-c",
    "sim.sumocfg",
    "--step-length",
    "1.0"
]

COMM_RANGE = 150.0

SELFISH_PROBABILITY = float(sys.argv[1]) if len(sys.argv) > 1 else 0.30

node_data = {}

# ===========================================================
# RL AGENT
# ===========================================================
agent = RLAgent(
    state_size=3,
    action_size=3
)

# ===========================================================
# PERSISTENT BRAIN / MULTI-RUN CONFIG
# ===========================================================
BRAIN_PATH = sys.argv[2] if len(sys.argv) > 2 else "iov_brain.pth"
NUM_RUNS = 5

# ===========================================================
# METRICS (reset each run inside run_simulation)
# ===========================================================
total_packets_generated = 0
total_packets_delivered = 0

packets_lost_despawn = 0
packets_lost_ttl = 0

total_delay_steps = 0
total_hops = 0

# ===========================================================
# HELPER FUNCTIONS
# ===========================================================
def calculate_distance(pos1, pos2):

    return math.sqrt(
        (pos1[0] - pos2[0])**2 +
        (pos1[1] - pos2[1])**2
    )


def initialize_new_vehicles(vehicle_ids):

    for vid in vehicle_ids:

        if vid not in node_data:

            is_selfish = (
                random.random() <
                SELFISH_PROBABILITY
            )

            node_data[vid] = {
                "is_selfish": is_selfish,
                "reputation": 1.0
            }


def get_neighbors(source_vid, all_vehicles):

    neighbors = []

    source_pos = traci.vehicle.getPosition(
        source_vid
    )

    for vid in all_vehicles:

        if vid != source_vid:

            target_pos = traci.vehicle.getPosition(
                vid
            )

            distance = calculate_distance(
                source_pos,
                target_pos
            )

            if distance <= COMM_RANGE:
                neighbors.append(vid)

    return neighbors

# ===========================================================
# MAIN SIMULATION
# ===========================================================
def run_simulation():

    global total_packets_generated
    global total_packets_delivered
    global packets_lost_despawn
    global packets_lost_ttl
    global total_delay_steps
    global total_hops

    total_packets_generated = 0
    total_packets_delivered = 0
    packets_lost_despawn = 0
    packets_lost_ttl = 0
    total_delay_steps = 0
    total_hops = 0

    traci.start(SUMO_CMD)

    packet_source = None
    packet_destination = None
    packet_current_node = None

    packet_start_step = 0
    packet_hops = 0

    packet_visited_nodes = set()

    last_state = None
    last_action = None

    step = 0

    while traci.simulation.getMinExpectedNumber() > 0:

        traci.simulationStep()

        active_vehicles = traci.vehicle.getIDList()

        initialize_new_vehicles(active_vehicles)

        # ===================================================
        # CURRENT NODE LEFT NETWORK
        # ===================================================
        if (
            packet_current_node is not None and
            packet_current_node not in active_vehicles
        ):

            packets_lost_despawn += 1

            if last_state is not None:
                agent.remember(last_state, last_action, -50, np.zeros(3), True)
                last_state = None

            packet_current_node = None

        # ===================================================
        # GENERATE NEW PACKET
        # ===================================================
        if (
            packet_current_node is None and
            len(active_vehicles) >= 2
        ):

            packet_source = random.choice(
                active_vehicles
            )

            packet_destination = random.choice(
                active_vehicles
            )

            while (
                packet_destination ==
                packet_source
            ):

                packet_destination = random.choice(
                    active_vehicles
                )

            packet_current_node = packet_source

            packet_start_step = step

            packet_hops = 0

            packet_visited_nodes = {
                packet_source
            }

            last_state = None
            last_action = None

            total_packets_generated += 1

            print(
                f"\n[!] PKT "
                f"{total_packets_generated} "
                f"| SRC: {packet_source} "
                f"| DEST: {packet_destination} "
                f"| EPSILON: "
                f"{agent.epsilon:.3f}"
            )

        # ===================================================
        # ROUTING
        # ===================================================
        if (
            packet_current_node and
            packet_current_node in active_vehicles
        ):

            # ===============================================
            # DESTINATION LEFT NETWORK
            # ===============================================
            if (
                packet_destination
                not in active_vehicles
            ):

                packets_lost_despawn += 1

                if last_state is not None:
                    agent.remember(last_state, last_action, -50, np.zeros(3), True)
                    last_state = None

                packet_current_node = None

                continue

            # ===============================================
            # TTL LIMIT
            # ===============================================
            if (
                step - packet_start_step
            ) > 30:

                packets_lost_ttl += 1

                if last_state is not None:
                    agent.remember(last_state, last_action, -100, np.zeros(3), True)
                    last_state = None

                packet_current_node = None

                continue

            else:

                neighbors = get_neighbors(
                    packet_current_node,
                    active_vehicles
                )

                # ===========================================
                # NO NEIGHBORS
                # ===========================================
                if not neighbors:

                    pass

                else:

                    # =======================================
                    # REMOVE SELFISH NODES
                    # =======================================
                    willing_neighbors = [

                        n for n in neighbors

                        if not node_data[n][
                            "is_selfish"
                        ]
                    ]

                    # =======================================
                    # LOOP PREVENTION
                    # =======================================
                    willing_neighbors = [

                        n for n in willing_neighbors

                        if n not in
                        packet_visited_nodes
                    ]

                    # =======================================
                    # IF VALID NEIGHBORS EXIST
                    # =======================================
                    if willing_neighbors:

                        dest_pos = (
                            traci.vehicle
                            .getPosition(
                                packet_destination
                            )
                        )

                        current_pos = (
                            traci.vehicle
                            .getPosition(
                                packet_current_node
                            )
                        )

                        current_distance = (
                            calculate_distance(
                                current_pos,
                                dest_pos
                            )
                        )

                        current_neighbors = (
                            len(
                                willing_neighbors
                            )
                        )

                        current_avg_trust = (

                            sum([

                                node_data[n][
                                    "reputation"
                                ]

                                for n in
                                willing_neighbors

                            ]) / current_neighbors
                        )

                        # ===================================
                        # CURRENT STATE
                        # ===================================
                        current_state = np.array([

                            current_distance,
                            current_neighbors,
                            current_avg_trust

                        ])

                        # ===================================
                        # RL ACTION
                        # ===================================
                        action = agent.act(
                            current_state
                        )

                        last_state = current_state
                        last_action = action

                        # ACTION 0 = GREEDY
                        if action == 0:

                            next_hop = min(

                                willing_neighbors,

                                key=lambda n:
                                calculate_distance(
                                    traci.vehicle
                                    .getPosition(n),
                                    dest_pos
                                )
                            )

                        # ACTION 1 = TRUST
                        elif action == 1:

                            next_hop = max(

                                willing_neighbors,

                                key=lambda n:
                                node_data[n][
                                    "reputation"
                                ]
                            )

                        # ACTION 2 = ESCAPE
                        else:

                            next_hop = random.choice(
                                willing_neighbors
                            )

                        # ===================================
                        # DISTANCE REWARD
                        # ===================================
                        next_pos = (
                            traci.vehicle
                            .getPosition(
                                next_hop
                            )
                        )

                        next_distance = (
                            calculate_distance(
                                next_pos,
                                dest_pos
                            )
                        )

                        distance_gain = (
                            current_distance -
                            next_distance
                        )

                        # Stronger reward shaping
                        reward = (
                            -1 +
                            (1.5 * distance_gain)
                        )

                        done = False

                        # ===================================
                        # LOOP PENALTY
                        # ===================================
                        if (
                            next_hop in
                            packet_visited_nodes
                        ):

                            reward -= 30

                        # ===================================
                        # SUCCESS BONUS
                        # ===================================
                        if (
                            next_hop ==
                            packet_destination
                        ):

                            reward += 200

                            done = True

                        # ===================================
                        # MOVE PACKET
                        # ===================================
                        packet_visited_nodes.add(
                            next_hop
                        )

                        packet_current_node = (
                            next_hop
                        )

                        packet_hops += 1

                        # ===================================
                        # SUCCESS HANDLING
                        # ===================================
                        if done:

                            delay = (
                                step -
                                packet_start_step
                            )

                            total_packets_delivered += 1

                            total_delay_steps += delay

                            total_hops += packet_hops

                            print(
                                f"[SUCCESS] "
                                f"Delivered in "
                                f"{delay} steps "
                                f"| Hops: "
                                f"{packet_hops}"
                            )

                            packet_current_node = None

                        # ===================================
                        # ACCURATE NEXT STATE
                        # ===================================
                        next_neighbors = (
                            get_neighbors(
                                next_hop,
                                active_vehicles
                            )
                        )

                        next_neighbors = [

                            n for n in
                            next_neighbors

                            if not node_data[n][
                                "is_selfish"
                            ]
                        ]

                        next_num_neighbors = max(
                            len(next_neighbors),
                            1
                        )

                        next_avg_trust = (

                            sum([

                                node_data[n][
                                    "reputation"
                                ]

                                for n in
                                next_neighbors

                            ]) / next_num_neighbors
                        )

                        next_state = np.array([

                            next_distance,
                            next_num_neighbors,
                            next_avg_trust

                        ])

                        # ===================================
                        # TRAIN DQN
                        # ===================================
                        agent.remember(

                            current_state,
                            action,
                            reward,
                            next_state,
                            done
                        )

                        agent.replay(
                            batch_size=32
                        )

        step += 1

    traci.close()

    # =======================================================
    # FINAL RESULTS
    # =======================================================
    print("\n" + "=" * 50)

    print("     DQN ROUTING RESULTS")

    print("=" * 50)

    print(
        f"Packets Generated: "
        f"{total_packets_generated}"
    )

    print(
        f"Delivered: "
        f"{total_packets_delivered}"
    )

    print(
        f"TTL Drops: "
        f"{packets_lost_ttl}"
    )

    print(
        f"Map Exit Losses: "
        f"{packets_lost_despawn}"
    )

    valid_packets = (
        total_packets_generated -
        packets_lost_despawn
    )

    pdr = 0.0
    avg_delay = 0.0
    avg_hops = 0.0

    if valid_packets > 0:

        pdr = (
            total_packets_delivered /
            valid_packets
        ) * 100

        print(
            f"PDR: "
            f"{pdr:.2f}%"
        )

    if total_packets_delivered > 0:

        avg_delay = (
            total_delay_steps /
            total_packets_delivered
        )

        avg_hops = (
            total_hops /
            total_packets_delivered
        )

        print(
            f"Average Delay: "
            f"{avg_delay:.2f}"
        )

        print(
            f"Average Hops: "
            f"{avg_hops:.2f}"
        )

    print("=" * 50)

    return {
        "generated": total_packets_generated,
        "delivered": total_packets_delivered,
        "ttl_drops": packets_lost_ttl,
        "despawn_losses": packets_lost_despawn,
        "pdr": pdr,
        "avg_delay": avg_delay,
        "avg_hops": avg_hops,
    }

# ===========================================================
# MULTI-RUN ENTRY POINT
# ===========================================================
if __name__ == "__main__":

    if agent.load(BRAIN_PATH):
        print(f"[BRAIN] Resumed from {BRAIN_PATH} | epsilon={agent.epsilon:.3f}")
    else:
        print("[BRAIN] No saved weights found — starting fresh")

    all_results = []

    for run in range(1, NUM_RUNS + 1):

        print(f"\n{'='*50}")
        print(f"  RUN {run}/{NUM_RUNS} | epsilon={agent.epsilon:.3f}")
        print(f"{'='*50}")

        results = run_simulation()
        all_results.append(results)

        agent.save(BRAIN_PATH)
        print(f"[BRAIN] Saved to {BRAIN_PATH}")

    # =======================================================
    # AGGREGATE SUMMARY
    # =======================================================
    print(f"\n{'='*50}")
    print("  AGGREGATE RESULTS ACROSS ALL RUNS")
    print(f"{'='*50}")

    for i, r in enumerate(all_results, 1):
        print(
            f"Run {i}: PDR={r['pdr']:.1f}%  "
            f"Delay={r['avg_delay']:.2f}s  "
            f"Hops={r['avg_hops']:.2f}  "
            f"Pkts={r['generated']}"
        )

    delivered_runs = [r for r in all_results if r["delivered"] > 0]
    if delivered_runs:
        avg_pdr = sum(r["pdr"] for r in all_results) / len(all_results)
        avg_delay = sum(r["avg_delay"] for r in delivered_runs) / len(delivered_runs)
        print(f"\nMean PDR:   {avg_pdr:.2f}%")
        print(f"Mean Delay: {avg_delay:.2f}s")
        print(f"Final epsilon: {agent.epsilon:.3f}")

    print("=" * 50)
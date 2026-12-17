#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import numpy as np
import time
import os
import cvxpy as cp
import sys
import warnings
 
warnings.simplefilter(action='ignore', category=FutureWarning) # To silence pandas concat future warning
"""FutureWarning: The behavior of DataFrame concatenation with empty or all-NA entries is deprecated.
In a future version, this will no longer exclude empty or all-NA columns when determining the result dtypes.
To retain the old behavior, exclude the relevant entries before the concat operation.
total_data_df = pd.concat([total_data_df, t_df], ignore_index=True)"""
 
from src.network.network import Network_STEVFNs
from src.results import GMPA_Results
from src.plotting import GMPA_plot_mitigation_curve
from src.results.compile_results import (
    load_readable_names, compile_scenario_results, split_by_metric,
    join_capacities, aggregate_emissions_by_country, aggregate_costs_by_technology,
    compile_npv_costs, append_and_save, to_website_version
)

def main():
    #### Define Input Files ####
    case_study_name = os.getenv("CASE_STUDY_NAME")
    if not case_study_name:
        raise ValueError("CASE_STUDY_NAME environment variable not set. Exiting.")
 
    base_folder = os.path.dirname(__file__)
    data_folder = os.path.join(base_folder, "data")
    case_study_folder = os.path.join(data_folder, "case_study", case_study_name)
    scenario_folders_list = [x[0] for x in os.walk(case_study_folder)][1:]
    network_structure_filename = os.path.join(case_study_folder, "Network_Structure.csv")
    results_filename = os.path.join(case_study_folder, "total_data.csv")
    website_total_data_filename = os.path.join(case_study_folder, "total_data_unrounded.csv")
    capacities_filename = os.path.join(case_study_folder, "capacities_total_data.csv")
    unrounded_results_filename = os.path.join(case_study_folder, "internal_total_data.csv")

    ### Read Input Files ###
    network_structure_df = pd.read_csv(network_structure_filename)
 
    ### Build Network ###
    print("========================== Building ==========================")
    start_time0 = time.time()
    my_network = Network_STEVFNs()
    my_network.build(network_structure_df)

    end_time = time.time()
    print("Time taken to build network = ", end_time - start_time0, "s")
    # total_df = pd.DataFrame()
    # total_df_1 = pd.DataFrame()
 
    for counter1 in range(len(scenario_folders_list)):
    # for counter1 in range(1):
        # Read Input Files ###
        scenario_folder = scenario_folders_list[-1-counter1]
        asset_parameters_filename = os.path.join(scenario_folder, "Asset_Parameters.csv")
        location_parameters_filename = os.path.join(scenario_folder, "Location_Parameters.csv")
        system_parameters_filename = os.path.join(scenario_folder, "System_Parameters.csv")
 
        asset_parameters_df = pd.read_csv(asset_parameters_filename)
        location_parameters_df = pd.read_csv(location_parameters_filename)
        system_parameters_df = pd.read_csv(system_parameters_filename)
        my_network.scenario_name = os.path.basename(scenario_folder)
        print(f"\n================== Updating for Scenario {my_network.scenario_name} ==================\n")
        ### Update Network Parameters ###
        start_time = time.time()
 
        my_network.update(location_parameters_df, asset_parameters_df, system_parameters_df)
        my_network.scenario_name = os.path.basename(scenario_folder)

        # Narrow down potential root cause of infeasibility if unknown:
        # diagnose_infeasibility(my_network)

        end_time = time.time()
        print("Time taken to update network = ", end_time - start_time, "s")
    
        ### Run Simulation ###
        start_time = time.time()
        solver_name = os.getenv("SOLVER_NAME", "CLARABEL").upper() # Make Clarabel default if running without wrapper run_cases.py
        if solver_name == "CLARABEL":
            my_network.problem.solve(solver=cp.CLARABEL, max_iter=100000, ignore_dpp=True, verbose=True)
        elif solver_name == "HIGHS":
            my_network.problem.solve(solver=cp.HIGHS, presolve="off")
        else:
            raise ValueError(f"Unknown solver: {solver_name}")
        end_time = time.time()

        ### Print status, key results and save output files ############
        print(f"----------------- Scenario {my_network.scenario_name} Main Results ----------------------\n")
        print("Time taken to solve problem = ", end_time - start_time, "s")
        print(my_network.problem.solution.status)
        if my_network.problem.value == float("inf"):
            continue
        print("Total cost to satisfy all demand = ", my_network.problem.value, " Billion USD")

        # --- Export results --- #
        if os.getenv("EXPORT_RESULTS", "1") == "1":
            try:
                export_results(my_network, network_structure_df, location_parameters_df,
                               case_study_name, case_study_folder, base_folder)
            except Exception:
                # Don't let a results-export bug kill remaining scenarios
                import traceback
                print(f"[export_results] failed for scenario {my_network.scenario_name}:")
                traceback.print_exc()
        else:
            print("Skipping results export (EXPORT_RESULTS=0)")

    final_time = time.time()

    print("------------------  All Scenarios Run  ------------------------\n",
          "Time to build network, run all scenarios, export and plot data",
          (final_time - start_time0)/60, "min")


def diagnose_infeasibility(net, tol=1e-6):
        """Locate source of infeasibility problem via node-balance slack

        Builds a relaxed copy of the problem, giving each node constraint a
        non-negative slack; minimises slack
        Nodes that need non-zero slack are those whose constraints cannot be satisfied
            - Curtailed nodes (net_output_flows <=0): relaxed to <= s
            - Equaliy nodes (net_output_flows == 0): relaxed to == s_pos - s_neg,
              reported slack is the sum
        Usage: Must be called after my_network.update(...) to have parameter values set 
        before diagnosing
        """
        cons, slacks = [], []
        for idx, node in net.nodes_df.items():
            if not node.constraints:
                continue
            e = node.net_output_flows
            if node.curtailment:                 # e <= 0
                s = cp.Variable(nonneg=True); cons.append(e <= s)
            else:                                # e == 0
                s = cp.Variable(nonneg=True); s2 = cp.Variable(nonneg=True)
                cons.append(e == s - s2); s = s + s2
            slacks.append((idx, s))
        prob = cp.Problem(cp.Minimize(sum(s for _, s in slacks)), cons)
        prob.solve(solver=cp.HIGHS, presolve="off")
        rows = [(*idx, float(s.value)) for idx, s in slacks if s.value > tol]
        df = pd.DataFrame(rows, columns=["location", "type", "time", "slack"])
        df.to_csv("infeas_slacks.csv", index=False) # save as a file separately
        print(df.groupby(["location", "type"])["slack"].agg(["count", "sum", "max"]))
        return df

def _tagged(path, tag):
    """Tag internal vs website results"""
    root, ext = os.path.splitext(path)
    return f"{root}-{tag}{ext}" if tag else path

def export_results(my_network, network_structure_df, location_parameters_df,
                   case_study_name, case_study_folder, base_folder, start_year=2026):
    """Compile and save results for the currently solved scenario.

    Writes (appending/overwriting per scenario_id + case_id):
      costs-over-time[-website].csv, installed-cap-over-time[-website].csv,
      dpacc-trajectories[-website].csv, emissions-over-time.csv,
      emissions-over-time-by-country.csv
    Call after a successful solve. Safe to skip when only testing feasibility.

    To skip exporting results: 
    # Linux/macOS
        EXPORT_RESULTS=0 uv run python run_cases.py AA BB CC DD
    # Windows PowerShell
        $env:EXPORT_RESULTS="0"; uv run python run_cases.py AA BB CC DD

    """
    readable_names_df = load_readable_names(
        os.path.join(base_folder, "src", "results", "readable_names.csv"))
    dpacc_trajectories_filename = os.path.join(case_study_folder, "dpacc-trajectories.csv")

    # Internal results, wind bins unbundled
    scenario_results_df = compile_scenario_results(
        my_network=my_network,
        network_structure_df=network_structure_df,
        location_parameters_df=location_parameters_df,
        readable_names_df=readable_names_df,
        scenario_id=my_network.scenario_name,
        case_id=case_study_name,
        start_year=start_year,
    )

    # Website results (wind bins summed)
    versions = {"": scenario_results_df,
                "website": to_website_version(scenario_results_df)}
    for tag, res_df in versions.items():
        costs_df, _ = split_by_metric(res_df)
        capacities_df = join_capacities(res_df)
        npv_df = compile_npv_costs(my_network, network_structure_df, location_parameters_df,
                                   readable_names_df, my_network.scenario_name, case_study_name)
        print(npv_df.columns.tolist())
        technology_trajectories_df = aggregate_costs_by_technology(npv_df)

        append_and_save(technology_trajectories_df, _tagged(dpacc_trajectories_filename, tag))
        append_and_save(costs_df, _tagged(os.path.join(case_study_folder, "costs-over-time.csv"), tag))
        append_and_save(capacities_df, _tagged(os.path.join(case_study_folder, "installed-cap-over-time.csv"), tag))

    _, emissions_df = split_by_metric(scenario_results_df)
    append_and_save(emissions_df, os.path.join(case_study_folder, "emissions-over-time.csv"))
    emissions_by_country_df = aggregate_emissions_by_country(emissions_df)
    append_and_save(emissions_by_country_df,
                    os.path.join(case_study_folder, "emissions-over-time-by-country.csv"))


if __name__ == "__main__":
    main()
 
import pulp
problem = pulp.LpProblem("Load_Optimization", pulp.LpMinimize)


time_periods = [1, 2, 3, 4, 5] 

#1 if the load is on, 0 if off
load_schedule = pulp.LpVariable.dicts("Load_Schedule", time_periods, cat='Binary')


power_usage = pulp.LpVariable.dicts("Power_Usage", time_periods, lowBound=0, cat='Continuous')
renewable_usage = pulp.LpVariable.dicts("Renewable_Usage", time_periods, lowBound=0, cat='Continuous')

# Battery storage variables (charge and discharge)
battery_charge = pulp.LpVariable.dicts("Battery_Charge", time_periods, lowBound=0, cat='Continuous')
battery_discharge = pulp.LpVariable.dicts("Battery_Discharge", time_periods, lowBound=0, cat='Continuous')
battery_level = pulp.LpVariable.dicts("Battery_Level", time_periods, lowBound=0, cat='Continuous')

# Parameters
cost_per_kWh = {1: 0.12, 2: 0.15, 3: 0.20, 4: 0.18, 5: 0.10}  
renewable_capacity = {1: 20, 2: 30, 3: 25, 4: 35, 5: 40}  
max_power = {1: 50, 2: 50, 3: 50, 4: 50, 5: 50} 
battery_capacity = 100  


problem += pulp.lpSum([cost_per_kWh[i] * (power_usage[i] - renewable_usage[i] + battery_discharge[i]) for i in time_periods]), "Total_Cost"

# Constraints

total_demand = 150
problem += pulp.lpSum([power_usage[i] for i in time_periods]) == total_demand, "Demand_Balance"


for i in time_periods:
    problem += renewable_usage[i] <= renewable_capacity[i], f"Renewable_Capacity_{i}"


for i in time_periods:
    problem += power_usage[i] <= load_schedule[i] * max_power[i], f"Max_Power_{i}"


for i in time_periods:
    
    if i == 1:
        problem += battery_level[i] == battery_charge[i] - battery_discharge[i], f"Battery_Level_{i}"
    else:
        problem += battery_level[i] == battery_level[i-1] + battery_charge[i] - battery_discharge[i], f"Battery_Level_{i}"
    
    
    problem += battery_level[i] <= battery_capacity, f"Battery_Capacity_{i}"


problem.solve()


print("Status:", pulp.LpStatus[problem.status])
for i in time_periods:
    print(f"Time {i}: Power Usage = {power_usage[i].varValue} kWh, Renewable Usage = {renewable_usage[i].varValue} kWh")
    print(f"Battery Charge = {battery_charge[i].varValue} kWh, Battery Discharge = {battery_discharge[i].varValue} kWh")
    print(f"Battery Level at Time {i} = {battery_level[i].varValue} kWh")

print("Total Cost of Electricity:", pulp.value(problem.objective))

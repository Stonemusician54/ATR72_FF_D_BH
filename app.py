import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import math

from models import calculate_retrofit_model 

def main():
    st.set_page_config(layout="wide", page_title="ATR 72-600 Hydrogen Retrofit Tool", page_icon="✈️")
    
    st.title("🛩️ ATR 72-600 Hydrogen Retrofit Tool")
    st.markdown("Evaluate the technical feasibility, economic impact, and range capability of retrofitting an ATR 72-600 to hydrogen-electric propulsion using fuel cells.")
    
    # ----- SIDEBAR PARAMS -----
    st.sidebar.header("🛠️ Input Parameters")
    
    # ----- ORANGE: VARIABLES (IMMEDIATELY VISIBLE) -----
    st.sidebar.subheader("Variable Inputs")
    required_range_km = st.sidebar.number_input("Required Range (km)", value=1402.5, format="%.1f")
    battery_mass_density = st.sidebar.number_input("Battery Mass Density (kWh/kg)", value=0.232, format="%.3f")
    fuel_cell_mass_density = st.sidebar.number_input("Fuel Cell Mass Density (kW/kg)", value=0.75, format="%.2f")
    h2_storage_density = st.sidebar.number_input("H2 Storage Mass Fraction", value=0.25, format="%.2f")
    fuel_cell_efficiency = st.sidebar.number_input("Fuel Cell Efficiency", value=0.60, format="%.2f")
    conv_fuel_price = st.sidebar.number_input("Conventional Fuel Price (£/kg)", value=0.875, format="%.3f")
    h2_fuel_cost = st.sidebar.number_input("Hydrogen Fuel Cost (£/kg)", value=12.00, format="%.2f")
    maintenance_rate = st.sidebar.number_input("Maintenance Rate (£/hr)", value=500.0)
    maintenance_delta = st.sidebar.number_input("Maintenance Cost Change Factor", value=0.05, format="%.2f")
        
    # ----- LESS IMPORTANT VALUES (COLLAPSED) -----
    st.sidebar.subheader("General Routing")
    with st.sidebar.expander("General Routing", expanded=False):
        climb_time_min = st.number_input("Climb Time (min)", value=17.5, format="%.1f")
        descent_time_min = st.number_input("Descent Time (min)", value=15.0, format="%.1f")
        taxi_out_time_min = st.number_input("Taxi Out Time (min)", value=10.0, format="%.1f")
        takeoff_climb_time_s = st.number_input("Takeoff/Initial Climb (s)", value=150)
        taxi_in_time_s = st.number_input("Taxi In Time (s)", value=600)
        max_power_deploy_time_min = st.number_input("Max Power Deployment (min)", value=5.0, format="%.1f")
        liquid_h2_density = st.number_input("Liquid H2 Energy Density (kWh/kg)", value=33.33, format="%.2f")

    # ----- FIXED INPUTS (COLLAPSED) -----
    st.sidebar.subheader("Fixed Aircraft Numbers")
    with st.sidebar.expander("ATR72 Fixed Specifications", expanded=False):
        normal_takeoff_power_shp = st.number_input("Normal Takeoff Power (SHP)", value=2475)
        max_power_shp = st.number_input("Maximum Power (SHP)", value=2750)
        max_continuous_shp = st.number_input("Maximum Continuous Power (SHP)", value=2500)
        max_climb_shp = st.number_input("Maximum Climb Power (SHP)", value=2192)
        max_cruise_shp = st.number_input("Maximum Cruise Power (SHP)", value=2132)
        
        st.markdown("---")
        atr72_max_range_km = st.number_input("ATR72 Max Range (km)", value=1402.5, format="%.1f")
        cruise_speed_kmh = st.number_input("Cruise Speed (km/h)", value=510)
        climb_speed_kmh = st.number_input("Climb Speed (km/h)", value=314.84, format="%.2f")
        descent_speed_kmh = st.number_input("Descent Speed (km/h)", value=444.5, format="%.2f")
        
        st.markdown("---")
        oew_max_payload_kg = st.number_input("OEW Max Payload (kg)", value=7550)
        atr72_seats = st.number_input("Baseline Seats", value=72)
        current_engine_mass_kg = st.number_input("Current Engine Mass (kg)", value=480.8, format="%.1f")
        current_fuel_mass_kg = st.number_input("Current Fuel Mass (kg)", value=2500)
        motor_mass_kg = st.number_input("Motor Mass (kg)", value=250)


    # ----- EVALUATE CORE MODEL -----
    res = calculate_retrofit_model(
        required_range_km=required_range_km,
        battery_mass_density=battery_mass_density,
        fuel_cell_mass_density=fuel_cell_mass_density,
        h2_storage_density=h2_storage_density,
        fuel_cell_efficiency=fuel_cell_efficiency,
        conv_fuel_price=conv_fuel_price,
        h2_fuel_cost=h2_fuel_cost,
        maintenance_rate=maintenance_rate,
        maintenance_delta=maintenance_delta,

        climb_time_min=climb_time_min,
        descent_time_min=descent_time_min,
        taxi_out_time_min=taxi_out_time_min,
        takeoff_climb_time_s=takeoff_climb_time_s,
        taxi_in_time_s=taxi_in_time_s,
        max_power_deploy_time_min=max_power_deploy_time_min,
        liquid_h2_density=liquid_h2_density,

        normal_takeoff_power_shp=normal_takeoff_power_shp,
        max_power_shp=max_power_shp,
        max_continuous_shp=max_continuous_shp,
        max_climb_shp=max_climb_shp,
        max_cruise_shp=max_cruise_shp,
        atr72_max_range_km=atr72_max_range_km,
        cruise_speed_kmh=cruise_speed_kmh,
        climb_speed_kmh=climb_speed_kmh,
        descent_speed_kmh=descent_speed_kmh,
        current_engine_mass_kg=current_engine_mass_kg,
        current_fuel_mass_kg=current_fuel_mass_kg,
        motor_mass_kg=motor_mass_kg,
        oew_max_payload_kg=oew_max_payload_kg,
        atr72_seats=atr72_seats
    )
    
    base_kwargs = {
        "required_range_km": required_range_km,
        "battery_mass_density": battery_mass_density,
        "fuel_cell_mass_density": fuel_cell_mass_density,
        "h2_storage_density": h2_storage_density,
        "fuel_cell_efficiency": fuel_cell_efficiency,
        "conv_fuel_price": conv_fuel_price,
        "h2_fuel_cost": h2_fuel_cost,
        "maintenance_rate": maintenance_rate,
        "maintenance_delta": maintenance_delta,
        "climb_time_min": climb_time_min,
        "descent_time_min": descent_time_min,
        "taxi_out_time_min": taxi_out_time_min,
        "takeoff_climb_time_s": takeoff_climb_time_s,
        "taxi_in_time_s": taxi_in_time_s,
        "max_power_deploy_time_min": max_power_deploy_time_min,
        "liquid_h2_density": liquid_h2_density,
        "normal_takeoff_power_shp": normal_takeoff_power_shp,
        "max_power_shp": max_power_shp,
        "max_continuous_shp": max_continuous_shp,
        "max_climb_shp": max_climb_shp,
        "max_cruise_shp": max_cruise_shp,
        "atr72_max_range_km": atr72_max_range_km,
        "cruise_speed_kmh": cruise_speed_kmh,
        "climb_speed_kmh": climb_speed_kmh,
        "descent_speed_kmh": descent_speed_kmh,
        "current_engine_mass_kg": current_engine_mass_kg,
        "current_fuel_mass_kg": current_fuel_mass_kg,
        "motor_mass_kg": motor_mass_kg,
        "oew_max_payload_kg": oew_max_payload_kg,
        "atr72_seats": atr72_seats
    }
    
    if res['remaining_h2_storage_mass_kg'] < 0:
        st.error("🚨 **Wing Mass Exceeded, Retrofit Not Viable**")
        
    # ----- DASHBOARD TABS -----
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Graphical Result Dashboard", "✈️ Real-World Route Deployment", "🌪️ Sensitivity Analysis", "🧮 Model Validation"])
    
    with tab1:
        st.subheader("Results Dashboard")
        
        # High Level Metrics Row
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Required Range", f"{res['range_km']:,.1f} km")
        
        delta_text = f"{res['theoretical_seats']} theoretically possible" if res['theoretical_seats'] > res['baseline_seats'] else f"{res['new_seats'] - res['baseline_seats']} vs Baseline"
        c2.metric("New Seating Capacity", f"{res['new_seats']} 💺", delta_text)
        
        if required_range_km < atr72_max_range_km:
            c3.metric("ARCASK (Conv.) ⚠️", f"£{res['cask_base']:.4f}", delta="Warning: Calculated at Max Range", delta_color="inverse")
        else:
            c3.metric("ARCASK (Conv.)", f"£{res['cask_base']:.4f}")
        c4.metric("ARCASK (H2)", f"£{res['cask_new']:.4f}", f"{((res['cask_new'] / res['cask_base']) - 1)*100:.1f}% vs. Conv." if res['cask_base'] > 0 else "N/A", delta_color="inverse")
        
        st.markdown("---")
        
        # Row for Visuals
        v1, v2 = st.columns(2)
        
        with v1:
            st.markdown("#### Seat Conversion & Payload Reduction")
            df_seats = pd.DataFrame({
                "Metric": ["Baseline Seats", "New Hydrogen Seats"],
                "Count": [res['baseline_seats'], res['new_seats']]
            })
            fig_seats = px.bar(df_seats, x="Metric", y="Count", color="Metric", 
                               title="Passenger Capacity Impact", text="Count",
                               color_discrete_sequence=["#3498db", "#2ecc71"])
            fig_seats.update_layout(showlegend=False)
            st.plotly_chart(fig_seats, use_container_width=True)
            
            df_payload = pd.DataFrame({
                "Category": ["Net Payload Retained", "Body Tank Total System Mass Added"],
                "Mass (kg)": [res['net_payload_kg'], res['body_tank_total_mass_kg']]
            })
            fig_payload = px.pie(df_payload, names="Category", values="Mass (kg)", hole=0.5,
                                 title="Max Payload Allocation Impact (kg)",
                                 color_discrete_sequence=["#2980b9", "#e74c3c"])
            st.plotly_chart(fig_payload, use_container_width=True)

        with v2:
            st.markdown("#### Economic ARCASK Comparison")
            df_cask = pd.DataFrame({
                "Propulsion Type": ["Conventional", "Hydrogen Retrofit"],
                "ARCASK Value (£)": [res['cask_base'], res['cask_new']]
            })
            fig_cask = px.bar(df_cask, x="Propulsion Type", y="ARCASK Value (£)", color="Propulsion Type",
                              title="Cost per Available Seat Kilometer (ARCASK)", text="ARCASK Value (£)",
                              color_discrete_sequence=["#9b59b6", "#1abc9c"])
            fig_cask.update_traces(texttemplate='£%{text:.4f}', textposition='outside')
            fig_cask.update_layout(showlegend=False)
            fig_cask.update_yaxes(range=[0, max(res['cask_base'], res['cask_new']) * 1.2]) 
            st.plotly_chart(fig_cask, use_container_width=True)
            
            st.markdown("---")
            st.markdown("#### Propulsive Mass Weights")
            df_mass = pd.DataFrame({
                "Component": ["Fuel Cell", "Motor", "Battery", "Fuel Storage Wing Mass", "Total Body Tank Sys Mass"],
                "Weight (kg)": [res['fuel_cell_mass_kg'], motor_mass_kg, res['battery_mass_kg'], res['remaining_h2_storage_mass_kg'], res['body_tank_total_mass_kg']]
            })
            fig_mass_breakdown = px.bar(df_mass, x="Component", y="Weight (kg)", title="Component Mass Distribution")
            st.plotly_chart(fig_mass_breakdown, use_container_width=True)
            
    with tab2:
        st.subheader("Real-World Route Deployment Analysis")
        st.markdown("Evaluating the retrofitted ATR 72 against its real-world network utilizing historical route-specific load factor demand.")
        
        map_c1, map_c2 = st.columns(2)
        with map_c1:
            reserve_margin = st.slider("Route Range Reserve Margin (%)", min_value=0, max_value=25, value=5, step=1) / 100.0
        with map_c2:
            peak_buffer = st.slider("Passenger Peak Load Buffer (+%)", min_value=0, max_value=50, value=10, step=1) / 100.0
        
        # Selected UK Domestic Routes mapped directly from user's operational chart
        real_routes = [
            {"Origin": "Aberdeen (ABZ)", "Dest": "Sumburgh (LSI)", "Dist (km)": 183, "Route Load Factor": 0.74, "Lat_O": 57.2019, "Lon_O": -2.1978, "Lat_D": 59.8789, "Lon_D": -1.2956},
            {"Origin": "Inverness (INV)", "Dest": "Edinburgh (EDI)", "Dist (km)": 185, "Route Load Factor": 0.74, "Lat_O": 57.5405, "Lon_O": -4.0475, "Lat_D": 55.9500, "Lon_D": -3.3725},
            {"Origin": "Glasgow (GLA)", "Dest": "Stornoway (SYY)", "Dist (km)": 220, "Route Load Factor": 0.74, "Lat_O": 55.8719, "Lon_O": -4.4331, "Lat_D": 58.2156, "Lon_D": -6.3311},
            {"Origin": "Southampton (SOU)", "Dest": "Manchester (MAN)", "Dist (km)": 275, "Route Load Factor": 0.74, "Lat_O": 50.9503, "Lon_O": -1.3568, "Lat_D": 53.3537, "Lon_D": -2.2750},
            {"Origin": "Manchester (MAN)", "Dest": "Exeter (EXT)", "Dist (km)": 320, "Route Load Factor": 0.74, "Lat_O": 53.3537, "Lon_O": -2.2750, "Lat_D": 50.7344, "Lon_D": -3.4139},
            {"Origin": "Manchester (MAN)", "Dest": "Aberdeen (ABZ)", "Dist (km)": 430, "Route Load Factor": 0.74, "Lat_O": 53.3537, "Lon_O": -2.2750, "Lat_D": 57.2019, "Lon_D": -2.1978},
            {"Origin": "Glasgow (GLA)", "Dest": "Sumburgh (LSI)", "Dist (km)": 450, "Route Load Factor": 0.74, "Lat_O": 55.8719, "Lon_O": -4.4331, "Lat_D": 59.8789, "Lon_D": -1.2956},
            {"Origin": "Southampton (SOU)", "Dest": "Edinburgh (EDI)", "Dist (km)": 595, "Route Load Factor": 0.74, "Lat_O": 50.9503, "Lon_O": -1.3568, "Lat_D": 55.9500, "Lon_D": -3.3725}
        ]
        
        route_results = []
        for rte in real_routes:
            tested_load_factor = min(1.0, rte["Route Load Factor"] * (1.0 + peak_buffer))
            current_route_pax = math.floor(atr72_seats * tested_load_factor)
            
            # Recalculate model exactly for this route's specifically required distance + reserve
            route_required_range = rte["Dist (km)"] * (1.0 + reserve_margin)
            
            route_kwargs = base_kwargs.copy()
            route_kwargs["required_range_km"] = route_required_range
            
            rte_res = calculate_retrofit_model(**route_kwargs)
            rte_seats = rte_res["new_seats"]
            
            if rte_seats < 0: # Checks if the base structure limits physically blocked the total routing matrix requirements.
                status = "Insufficient Range"
                rte_seats = 0
            elif rte_seats < current_route_pax:
                status = f"Spills {current_route_pax - rte_seats} Pax"
            else:
                status = "Viable"
                
            route_results.append({
                "Route": f"{rte['Origin']} ✈️ {rte['Dest']}",
                "Distance": f"{rte['Dist (km)']} km",
                "Tested Route Load": f"{tested_load_factor*100:.0f}%",
                "Tested Route Pax": current_route_pax,
                "New Aircraft Capacity": rte_seats,
                "Deployment Status": status
            })
            
        df_routes = pd.DataFrame(route_results)
        
        # Build an interactive map using plotly
        fig_map = go.Figure()
        
        for i, row in df_routes.iterrows():
            orig_lat = real_routes[i]["Lat_O"]
            orig_lon = real_routes[i]["Lon_O"]
            dest_lat = real_routes[i]["Lat_D"]
            dest_lon = real_routes[i]["Lon_D"]
            
            status = row["Deployment Status"]
            if status == "Viable":
                lcolor = "#2ecc71" # Green
            elif "Spills" in status:
                lcolor = "#f39c12" # Orange
            else:
                lcolor = "#e74c3c" # Red
                
            fig_map.add_trace(go.Scattergeo(
                lon=[orig_lon, dest_lon],
                lat=[orig_lat, dest_lat],
                mode='lines+markers',
                line=dict(width=2.5, color=lcolor),
                marker=dict(size=8, color=lcolor),
                name=row["Route"],
                hoverinfo='text',
                text=f"{row['Route']} | Status: {status}"
            ))
            
        fig_map.update_layout(
            title="Global Network Deployment Suitability",
            showlegend=False,
            geo=dict(
                projection_type='mercator',
                showland=True,
                landcolor='rgba(150, 150, 150, 0.2)',
                countrycolor='rgba(150, 150, 150, 0.3)',
                coastlinecolor='rgba(150, 150, 150, 0.4)',
                showocean=True,
                oceancolor='rgba(0, 0, 0, 0)',
                lataxis_showgrid=False,
                lonaxis_showgrid=False,
                bgcolor='rgba(0,0,0,0)'
            ),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            margin=dict(l=0, r=0, t=40, b=0),
            height=500
        )
        st.plotly_chart(fig_map, use_container_width=True)
        
        # Highlight logic
        def highlight_status(val):
            if val == "Viable":
                return 'color: #2ecc71; font-weight: bold;'
            elif "Spills" in val:
                return 'color: #f39c12; font-weight: bold;'
            else:
                return 'color: #e74c3c; font-weight: bold;'
                
        st.dataframe(df_routes.style.map(highlight_status, subset=['Deployment Status']), use_container_width=True)
        
        viable_count = sum(1 for r in route_results if r["Deployment Status"] == "Viable")
        st.success(f"**Network Viability Summary:** {viable_count} out of 10 routes are economically and operationally viable without spilling passengers or exceeding range limits.")

    with tab3:
        st.subheader("Sensitivity Analysis (Hydrogen ARCASK & Performance)")
        st.markdown("This tab displays a Tornado chart highlighting which variable inputs have the largest impact on the final retrofitted aircraft when tested against percentage shifts.")
        
        c3_1, c3_2 = st.columns(2)
        with c3_1:
            variation_pct = st.slider("Variation Percentage (±)", min_value=5, max_value=50, value=20, step=5) / 100.0
        with c3_2:
            target_metric = st.selectbox("Target Output Metric", ["ARCASK (H2) (£)", "New Seating Capacity", "Payload Limitation (Body Tank Mass kg)"])
        
        sensitivity_vars = {
            "Hydrogen Cost (£/kg)": "h2_fuel_cost",
            "Fuel Cell Mass Density": "fuel_cell_mass_density",
            "H2 Storage Mapping Mass": "h2_storage_density",
            "Fuel Cell Efficiency": "fuel_cell_efficiency",
            "Required Route Range (km)": "required_range_km",
            "Battery Mass Density": "battery_mass_density",
            "Maintenance Delta": "maintenance_delta"
        }
        
        metric_key = "cask_new"
        if target_metric == "New Seating Capacity":
            metric_key = "new_seats"
        elif target_metric == "Payload Limitation (Body Tank Mass kg)":
            metric_key = "body_tank_total_mass_kg"
            
        base_metric_val = res[metric_key]
        
        sens_data = []
        for label, kwarg_key in sensitivity_vars.items():
            base_val = base_kwargs[kwarg_key]
            
            for direction, pct in [("Decrease", 1.0 - variation_pct), ("Increase", 1.0 + variation_pct)]:
                test_kwargs = base_kwargs.copy()
                test_kwargs[kwarg_key] = base_val * pct
                
                # Re-run model
                test_res = calculate_retrofit_model(**test_kwargs)
                test_val = test_res[metric_key]
                delta_val = test_val - base_metric_val
                
                sens_data.append({
                    "Parameter": label,
                    "Variation": direction,
                    "Delta": delta_val,
                    "Absolute Delta": abs(delta_val)
                })
                
        df_sens = pd.DataFrame(sens_data)
        
        # Sorting
        max_deltas = df_sens.groupby("Parameter")["Absolute Delta"].max().sort_values(ascending=True)
        
        fig_tornado = go.Figure()
        
        df_dec = df_sens[df_sens["Variation"] == "Decrease"]
        df_dec = df_dec.set_index("Parameter").reindex(max_deltas.index).reset_index()
        
        fig_tornado.add_trace(go.Bar(
            y=df_dec["Parameter"],
            x=df_dec["Delta"],
            name=f"-{int(variation_pct*100)}% Shift",
            orientation='h',
            marker_color='#e74c3c'
        ))
        
        df_inc = df_sens[df_sens["Variation"] == "Increase"]
        df_inc = df_inc.set_index("Parameter").reindex(max_deltas.index).reset_index()
        
        fig_tornado.add_trace(go.Bar(
            y=df_inc["Parameter"],
            x=df_inc["Delta"],
            name=f"+{int(variation_pct*100)}% Shift",
            orientation='h',
            marker_color='#2ecc71'
        ))
        
        fig_tornado.update_layout(
            title=f"Sensitivity Tornado: Absolute Impact on {target_metric}",
            barmode='relative',
            xaxis_title=f"Net Change in {target_metric}",
            yaxis_title="Parameters (Ordered by Impact)"
        )
        fig_tornado.add_vline(x=0, line_width=1, line_color="gray")
        st.plotly_chart(fig_tornado, use_container_width=True)

    with tab4:
        st.subheader("Calculated Variables Verification")
        st.markdown("Direct 1:1 sync with the core model definitions.")

        c41, c42 = st.columns(2)

        with c41:
            st.markdown(f"**Section 1.4 REQUIREMENTS**")
            st.markdown(f"- Energy per engine: `{res['energy_per_engine_kwh']:,.5f} kWh`")
            st.markdown(f"- Battery energy requirement: `{res['battery_energy_req_kwh']:,.5f} kWh`")

            st.markdown(f"**Section 1.5 & 1.6 MASS MODEL & STORAGE**")
            st.markdown(f"- Fuel cell mass: `{res['fuel_cell_mass_kg']:,.5f} kg`")
            st.markdown(f"- Battery mass: `{res['battery_mass_kg']:,.5f} kg`")
            st.markdown(f"- Remaining storage mass/wing: `{res['remaining_h2_storage_mass_kg']:,.5f} kg`")
            st.markdown(f"- Hydrogen mass per wing: `{res['h2_mass_per_wing_kg']:,.5f} kg`")

        with c42:
            st.markdown(f"**Section 1.7 ENERGY SOLVE**")
            st.markdown(f"- Wing tank energy: `{res['wing_tank_energy_kwh']:,.5f} kWh`")
            st.markdown(f"- Body tank energy required: `{res['body_tank_energy_kwh']:,.5f} kWh`")
            st.markdown(f"- Body tank hydrogen mass: `{res['body_h2_mass_kg']:,.5f} kg`")
            st.markdown(f"- Body tank total system mass: `{res['body_tank_total_mass_kg']:,.5f} kg`")

            st.markdown(f"**Section 1.8 & ARCASK**")
            st.markdown(f"- Net payload: `{res['net_payload_kg']:,.5f} kg`")
            st.markdown(f"- H2 seats before rounding: `{res['h2_seats']:,.5f}`")
            st.markdown(f"- H2 seats rounded down: `{res['new_seats']} seats`")
            st.markdown(f"- Hydrogen fuel mass: `{res['h2_fuel_total_mass_kg']:,.5f} kg`")
            st.markdown(f"- ARCASK CORE CONV: `£{res['cask_base']:,.6f}`")
            st.markdown(f"- ARCASK CORE H2: `£{res['cask_new']:,.6f}`")

if __name__ == "__main__":
    main()

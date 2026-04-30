import math

def calculate_retrofit_model(
    # =============================================================================
    # INPUTS — ORANGE  (Numbers that may Vary)
    # =============================================================================
    required_range_km          = 1402.5,
    battery_mass_density       = 0.232,
    fuel_cell_mass_density     = 0.75,
    h2_storage_density         = 0.25,
    fuel_cell_efficiency       = 0.6,
    conv_fuel_price            = 0.875,
    h2_fuel_cost               = 12.0,
    maintenance_rate           = 500,
    maintenance_delta          = 0.05,

    #==============================================================================
    # Less Important Values
    #==============================================================================
    climb_time_min             = 17.5,
    descent_time_min           = 15.0,
    taxi_out_time_min          = 10.0,
    takeoff_climb_time_s       = 150,
    taxi_in_time_s             = 600,
    max_power_deploy_time_min  = 5,
    liquid_h2_density          = 39.4,

    # =============================================================================
    # INPUTS — PURPLE  (ATR72 Fixed Numbers — aircraft specification inputs)
    # =============================================================================
    normal_takeoff_power_shp   = 2475,
    max_power_shp              = 2750,
    max_continuous_shp         = 2500,
    max_climb_shp              = 2192,
    max_cruise_shp             = 2132,

    atr72_max_range_km         = 1402.5,

    cruise_speed_kmh           = 510,
    climb_speed_kmh            = 314.84,
    descent_speed_kmh          = 444.5,

    current_engine_mass_kg     = 480.8,
    current_fuel_mass_kg       = 2500,
    motor_mass_kg              = 250,

    oew_max_payload_kg         = 7550,
    atr72_seats                = 72
):
    # =============================================================================
    # SECTION 1.1 — ENGINE PERFORMANCE  (SHP → kW)
    # =============================================================================
    SHP_TO_KW = 0.7457

    normal_takeoff_kw  = normal_takeoff_power_shp * SHP_TO_KW
    max_power_kw       = max_power_shp            * SHP_TO_KW
    max_continuous_kw  = max_continuous_shp       * SHP_TO_KW
    max_climb_kw       = max_climb_shp            * SHP_TO_KW
    max_cruise_kw      = max_cruise_shp           * SHP_TO_KW

    # =============================================================================
    # SECTION 1.2 — RANGE REQUIREMENTS  (based on ATR72 max range)
    # =============================================================================
    cruise_speed_kms  = cruise_speed_kmh  / 3600.0
    climb_speed_kms   = climb_speed_kmh   / 3600.0
    descent_speed_kms = descent_speed_kmh / 3600.0

    climb_time_s   = climb_time_min   * 60.0
    descent_time_s = descent_time_min * 60.0

    climb_distance_km    = climb_time_s   * climb_speed_kms
    descent_distance_km  = descent_time_s * descent_speed_kms
    cruise_distance_km   = atr72_max_range_km - (climb_distance_km + descent_distance_km)
    cruise_time_s        = cruise_distance_km / cruise_speed_kms

    # =============================================================================
    # SECTION 1.3 — FLIGHT STAGING  (sized for ATR72 max range)
    # =============================================================================
    idle_power_kw   = 0.07 * max_power_kw
    taxi_out_time_s = taxi_out_time_min * 60.0

    taxi_out_energy_kws  = taxi_out_time_s      * idle_power_kw
    takeoff_energy_kws   = takeoff_climb_time_s * normal_takeoff_kw
    climb_energy_kws     = climb_time_s         * max_climb_kw
    cruise_energy_kws    = cruise_time_s        * max_cruise_kw
    descent_energy_kws   = descent_time_s       * idle_power_kw
    taxi_in_energy_kws   = taxi_in_time_s       * idle_power_kw

    total_energy_propulsive_kws = (takeoff_energy_kws + climb_energy_kws + cruise_energy_kws + descent_energy_kws)

    # =============================================================================
    # SECTION 1.4 — POWER & ENERGY REQUIREMENTS
    # =============================================================================
    energy_per_engine_kwh    = total_energy_propulsive_kws / 3600.0
    max_power_req_kw         = max_power_kw
    max_continuous_req_kw    = max_continuous_kw

    power_from_fuel_cell_kw  = max_continuous_req_kw
    power_from_battery_kw    = max_power_req_kw - max_continuous_req_kw

    battery_energy_req_kwh = ((max_power_deploy_time_min / 60.0) * power_from_battery_kw) + (taxi_out_energy_kws / 3600.0)

    # =============================================================================
    # SECTION 2.1 — MASS MODELLING
    # =============================================================================
    total_current_mass_kg        = current_engine_mass_kg + current_fuel_mass_kg

    fuel_cell_mass_kg            = power_from_fuel_cell_kw / fuel_cell_mass_density
    battery_mass_kg              = battery_energy_req_kwh  / battery_mass_density

    remaining_h2_storage_mass_kg = total_current_mass_kg - (fuel_cell_mass_kg + motor_mass_kg + battery_mass_kg)

    # =============================================================================
    # SECTION 2.2 — HYDROGEN STORAGE
    # =============================================================================
    h2_mass_per_wing_kg = remaining_h2_storage_mass_kg * h2_storage_density

    # =============================================================================
    # SECTION 2.3 — SOLVING FOR REQUIRED ENERGIES
    # =============================================================================
    wing_tank_energy_kwh    = liquid_h2_density * h2_mass_per_wing_kg

    body_tank_energy_kwh    = ((2 * energy_per_engine_kwh) / fuel_cell_efficiency) - (2 * wing_tank_energy_kwh)

    body_h2_mass_kg         = body_tank_energy_kwh / liquid_h2_density
    body_tank_total_mass_kg = body_h2_mass_kg / h2_storage_density

    total_energy_kwh        = wing_tank_energy_kwh + wing_tank_energy_kwh + body_tank_energy_kwh

    # =============================================================================
    # SECTION 2.4 — RANGE WEIGHT ANALYSIS
    # =============================================================================
    climb_descent_range_km  = climb_distance_km + descent_distance_km
    cruise_range_km         = required_range_km - climb_descent_range_km

    energy_fixed_kwh   = (takeoff_energy_kws + climb_energy_kws + descent_energy_kws) / 3600.0
    cruise_time_new_s  = (required_range_km - climb_distance_km - descent_distance_km) / cruise_speed_kms
    energy_cruise_kwh  = (cruise_time_new_s * max_cruise_kw) / 3600.0

    energy_total_kwh         = (energy_cruise_kwh + energy_fixed_kwh) * 2
    energy_with_efficiency   = energy_total_kwh / fuel_cell_efficiency
    h2_mass_required_kg      = energy_with_efficiency / liquid_h2_density

    wing_tank_h2_total_kg    = h2_mass_per_wing_kg * 2
    h2_remaining_body_kg     = h2_mass_required_kg - wing_tank_h2_total_kg
    body_tank_mass_storage   = body_tank_total_mass_kg - body_h2_mass_kg
    total_body_tank_mass     = body_tank_mass_storage + h2_remaining_body_kg

    # =============================================================================
    # SECTION 2.5 — EFFECTS ON PAYLOAD
    # =============================================================================
    payload_ratio    = oew_max_payload_kg / atr72_seats
    net_payload_kg   = oew_max_payload_kg - total_body_tank_mass
    h2_seats         = net_payload_kg / payload_ratio
    theoretical_h2_seats_int = math.floor(h2_seats)
    h2_seats_int     = min(theoretical_h2_seats_int, atr72_seats)

    # =============================================================================
    # SECTION 3 — CASK MODEL
    # =============================================================================
    stage_time_hrs        = (climb_time_s + cruise_time_s + descent_time_s) / 3600.0
    stage_length_km       = atr72_max_range_km
    seats_conv            = atr72_seats
    seats_h2              = h2_seats_int

    conv_fuel_mass_kg     = current_fuel_mass_kg * 2
    h2_fuel_total_mass_kg = body_h2_mass_kg + h2_mass_per_wing_kg + h2_mass_per_wing_kg

    CASK_conv = (conv_fuel_mass_kg * conv_fuel_price) / (seats_conv * stage_length_km) if (seats_conv * stage_length_km) > 0 else 0
    CASK_h2   = ((h2_fuel_total_mass_kg * h2_fuel_cost) + (maintenance_delta * maintenance_rate * stage_time_hrs)) / (seats_h2 * stage_length_km) if (seats_h2 * stage_length_km) > 0 else 0

    return {
        "fuel_cell_mass_kg": fuel_cell_mass_kg,
        "battery_mass_kg": battery_mass_kg,
        "h2_mass_per_wing_kg": h2_mass_per_wing_kg,
        "body_tank_total_mass_kg": body_tank_total_mass_kg,
        "net_payload_kg": net_payload_kg,
        "new_seats": h2_seats_int,
        "theoretical_seats": theoretical_h2_seats_int,
        "baseline_seats": atr72_seats,
        "cask_base": CASK_conv,
        "cask_new": CASK_h2,
        "range_km": required_range_km,
        "energy_per_engine_kwh": energy_per_engine_kwh,
        "battery_energy_req_kwh": battery_energy_req_kwh,
        "remaining_h2_storage_mass_kg": remaining_h2_storage_mass_kg,
        "wing_tank_energy_kwh": wing_tank_energy_kwh,
        "body_tank_energy_kwh": body_tank_energy_kwh,
        "body_h2_mass_kg": body_h2_mass_kg,
        "h2_seats": h2_seats,
        "h2_fuel_total_mass_kg": h2_fuel_total_mass_kg
    }

# namelist = f"""
# &time_control
#  run_days                            = 4,
#  run_hours                           = 18,
#  run_minutes                         = 0,
#  run_seconds                         = 0,
#  start_year                          = 2011, 
#  start_month                         = 09,   
#  start_day                           = 25,   
#  start_hour                          = 00,   
#  end_year                            = 2011, 
#  end_month                           = 09,   
#  end_day                             = 29,   
#  end_hour                            = 18,   
#  interval_seconds                    = 21600,
#  input_from_file                     = .true.,
#  history_interval                    = 360,  
#  frames_per_outfile                  = 1, 
#  restart                             = .false.,
#  restart_interval                    = 360,
#  io_form_history                     = 2,
#  io_form_restart                     = 2,
#  io_form_input                       = 2,
#  io_form_boundary                    = 2,
#  history_outname = '/home/zkk/Build_WRF/WRF/test/em_real/wrfout/wrf_run{run_id}/wrfout_d<domain>_<date>'
#  /

#  &domains
#  time_step                           = 30,
#  time_step_fract_num                 = 0,
#  time_step_fract_den                 = 1,
#  max_dom                             = 1,
#  e_we                                = 256,    
#  e_sn                                = 158,    
#  e_vert                              = 33,    
#  p_top_requested                     = 5000,
#  num_metgrid_levels                  = 27,
#  num_metgrid_soil_levels             = 4,
#  dx                                  = 9000, 
#  dy                                  = 9000, 
#  grid_id                             = 1,     
#  parent_id                           = 0,     
#  i_parent_start                      = 1,    
#  j_parent_start                      = 1,     
#  parent_grid_ratio                   = 1,     
#  parent_time_step_ratio              = 1,    
#  feedback                            = 1,
#  smooth_option                       = 0,
#  sfcp_to_sfcp = .true.,
#  /

#  &physics
#  mp_physics                          = 3,     
#  ra_lw_physics                       = 1,     
#  ra_sw_physics                       = 1,     
#  radt                                = 30,    
#  sf_sfclay_physics                   = 1,     
#  sf_surface_physics                  = 2,     
#  bl_pbl_physics                      = 1,     
#  bldt                                = 0,    
#  cu_physics                          = 1,     
#  cudt                                = 5,     
#  isfflx                              = 1,
#  ifsnow                              = 1,
#  icloud                              = 1,
#  surface_input_source                = 1,
#  num_soil_layers                     = 4,
#  sf_urban_physics                    = 0,   
#  /

#  &fdda
#  /

#  &dynamics
#  hybrid_opt                          = 2, 
#  w_damping                           = {},
#  diff_opt                            = {},      
#  km_opt                              = {},      
#  diff_6th_opt                        = {},      
#  diff_6th_factor                     = {},   
#  base_temp                           = 290.
#  damp_opt                            = 3,
#  zdamp                               = {}.,  
#  dampcoef                            = {},    
#  khdif                               = 0,      
#  kvdif                               = 0,      
#  non_hydrostatic                     = .true., 
#  moist_adv_opt                       = 1,      
#  scalar_adv_opt                      = 1,         
#  gwd_opt                             = 1,
#  /

#  &bdy_control
#  spec_bdy_width                      = 5,
#  specified                           = .true.
#  /

#  &grib2
#  /

#  &namelist_quilt
#  nio_tasks_per_group = 0,
#  nio_groups = 1,
#  /
# """
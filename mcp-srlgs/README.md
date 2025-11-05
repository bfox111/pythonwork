# MCP SRLG Support

Ciena automates SRLG support for the IP Routing/MPLS network by assigning SRLG vlaues to L0 ROADM nodes, ROADM degrees, Add Drop banks, and line cards.  In addition, Ciena provides APIs for customers to retrieve and unused fiber SRLG and assign that SRLG to fibers that share a risk.

## Variables to set up SRLG information to be used in the network.

### Definition of SRLG Format

    srlg_int_format:
      - name: "subNetwork"
        startPos : 4
        length : 5
      - name: "riskType"
        startPos : 9
        length : 4
      - name: "riskValue"
        startPos : 13
        length : 20

### Definition of SRLG Risk Types

      srlg_risk_types:
      - name: "Photonic Node"
        value : "1"
      - name: "ExternalConduit"
        value : "0"
      - name: "ROADM Degree"
        value : "2"
      - name: "Add/Drop Bank"
        value : "3"
      - name: "Line Module"
        value : "6"

### PECs assiciated with each SRLG Risk Type

    srlg_rt_pecs:
      - riskType: "ROADM Degree"
        values : ["NTK722AA"]
      - riskType: "Add/Drop Bank"
        values : ["NTK723AA", "NTK720CA"]
      - riskType: "Line Module"
        values : ["NTK762EA", "NTK762MA", "NTK614AA"]

### SRLG Regions

    srlg_regions:
      - name: "NorthEastRegion"
        value : "1"
      - name: "SouthEastRegion"
        value : "2"
      - name: "NorthWestRegion"
        value : "3"
      - name: "SouthWestRegion"
        value : "4"

## Super Playbooks

### **superplay_setup_srlg_network.yml**       

Sets the SRLG format, risk types, PECs, and Regions.  Assigns Region to nodes declared in play.  Creates external SRLG pool for conduits.  (Should only be run once - not necessarily in superplay.)

#### Included Playbooks

- setup_srlg_format.yml
- setup_srlg_risk_types.yml
- setup_srlg_pecs.yml
- setup_srlg_regions.yml
- setup_region_on_nodes.yml
- setup_create_conduit_srlg_pool.yml

### **myplay_apply_conduit_srlg_to_fibers.yml**       

Calls a task to retrieve a new conduit srlg.  The srlg is returned in the variable srlg.

    - import_tasks: task_get_new_srlg.yml
      vars:
        label: "RTE9"
        region: "NorthEastRegion"

Then apply the returned SRLG to declared fibers.

    - import_playbook: apply_srlg_to_fiber.yml
      vars:
        nodeA: "65T-Boston"
        rlaA:  "1-2"
        nodeZ: "65T-Waltham"
        rlaZ:  "1-1"
        srlg:  "{{ srlg }}"

    - import_playbook: apply_srlg_to_fiber.yml
      vars:
        nodeA: "65T-Boston"
        rlaA:  "1-12"
        nodeZ: "65T-Weston"
        rlaZ:  "1-2"
        srlg:  "{{ srlg }}"

### **superplay_apply_srlgs_to_network.yml**       

Auto-assign the SRLGs to nodes and equipment, determine shareables in the network, assign SRLGs to IP interfaces, shareables to facility bypass profiles, and write all the information to the network.

#### Included Playbooks

- auto_assign_nodes.yml
- auto_assign_equipment.yml
- auto_derive_shareable_srlgs.yml
- auto_derive_ip_intf_srlgs.yml
- audit_and_write_fb_profiles.yml
- setup_create_conduit
- srlg_poolshow_planned_vs_discovered_srlgs.yml
- write_to_network.yml


### **superplay_cache_network_information.yml**       

Cache information from the network into data files.  This information can be used in subsequent software calls.

#### Included Playbooks

- cache_node_ids.yml
- cache_all_fibers.yml
- cache_tpes.yml
- cache_fres.yml

### **superplay_remove_srlgs_from_network.yml**       

Clean up all SRLGs from network and MCP (for testing).

#### Included Playbooks

- clear_shareable_srlgs.yml
- audit_and_write_fb_profiles.yml
- clear_auto_assign_nodes.yml
- clear_auto_assign_equipment.yml
- auto_derive_shareable_srlgs.yml
- show_planned_vs_discovered_srlgs.yml
- release_all_allocated_conduit_srlgs.yml
- auto_derive_ip_intf_srlgs.yml
- write_to_network.yml

## Show Playbooks

- show_all_allocated_conduit_srlgs.yml
- show_all_ip_intf_srlgs.yml
- show_fibers_with_srlg.yml             -e srlg=srlg-number
- show_ip_intf_srlgs.yml                -e node=node-name ip_intf=ip-interface-name
- show_node_id.yml                      -e node=node-name
- show_planned_vs_discovered_srlgs.yml
- show_srlg_details.yml                 -e srlg=srlg-number
- show_srlgs_on_fiber.yml               -e nodeA=node tlaA=port nodeZ=node tlaZ=port

## Show tasks that are used in Playbooks

- task_apply_region_to_node.yml
- task_apply_srlg_to_fiber.yml
- task_await_job_completion.yml
- task_get_new_srlg.yml
- task_get_product_ids.yml
- task_get_srlg_info.yml
- task_get_srlgs_on_fiber.yml
- task_get_token.yml
- task_overwrite_srlg_to_fiber.yml
#!/usr/bin/env python
"""
Author: Barbara A. Fox <bfox@ciena.com>

File contains custom filters for use in Ansible playbooks.
https://www.ansible.com/
"""

import pprint
import requests
import json
import jmespath
import os

class FilterModule:
    """
    Defines a filter module object.
    """

    @staticmethod
    def filters():
        """
        Return a list of hashes where the key is the filter
        name exposed to playbooks and the value is the function.
        """
        return {
            'node_parser': FilterModule.node_parser,
            'srlg_parser': FilterModule.srlg_parser,
            'srlg_format_parser': FilterModule.srlg_format_parser,
            'srlg_struct_diff': FilterModule.srlg_struct_diff,
            'srlg_risks_parser': FilterModule.srlg_risks_parser,
            'srlg_risks_diff': FilterModule.srlg_risks_diff,
            'srlg_regions_parser': FilterModule.srlg_regions_parser,
            'srlg_regions_diff': FilterModule.srlg_regions_diff,
            'srlg_risk_info': FilterModule.srlg_risk_info,
            'srlg_pecs_parser': FilterModule.srlg_pecs_parser,
            'srlg_pecs_diff': FilterModule.srlg_pecs_diff

        }

    @staticmethod
    def srlg_parser(srlg_info, srlg):
        """
        Determine on which resourced the SRLG exists.

        Auto-assigned values:

        "auto": {
            "assignedResources": [
                {
                    "resourceType": "equipment",
                    "resourceIds": [
                        "0005992b-b598-3d0a-afef-1f895472fb43::EQPT_1_4"
                    ]
                }
            ]
        }

        Manually assigned values:

        "manual": {
            "assignedResources": [
                {
                    "resourceType": "fres",
                    "resourceIds": [
                        "-4429078174125413972",
                        "6547541799339513295",
                        "372537836996743803"
                    ]
                }
            ]
        }
        """
        pp = pprint.PrettyPrinter(indent=2)

        return_dict = {}
        with open('data/srlg_data.json') as json_file:  
            all_srlg_dict = json.load(json_file) 

        if 'auto' in srlg_info:
            return_dict.update( { srlg : all_srlg_dict[srlg] } )
        elif 'manual' in srlg_info:
            sub_dict = all_srlg_dict[srlg] 
            resourceType = jmespath.search("manual.assignedResources[0].resourceType", srlg_info)
            resourceIds = jmespath.search("manual.assignedResources[0].resourceIds", srlg_info)

            if resourceType == "fres":
                with open('data/fiber_id_to_label.json') as json_file:  #-baf
                    fiber_id_dict = json.load(json_file)
                    fiber_list = []          
                    for fiber in resourceIds:
                        fiber_list.append(fiber_id_dict[fiber])
            sub_dict.update({ "fiber" : fiber_list })

            return_dict.update( { srlg : sub_dict } )
        else:
            return_dict = {"Unknown": "-1"}

        return return_dict

    @staticmethod
    def srlg_risk_info(srlg_list):
        """
        Parse region, risk type, and risk value
        Save in sub_dict to srlg value.

        """
        pp = pprint.PrettyPrinter(indent=2)

        return_dict = {}

        srlg_risk_info_list = []

        for srlg in srlg_list:

            id = jmespath.search("attributes.srlgValue", srlg)
            region = jmespath.search("attributes.srlgStructuredValue.Region", srlg)
            sub_dict = { "region": region}
            sub_dict.update( {"risk_type": jmespath.search("attributes.srlgStructuredValue.riskType", srlg)})
            sub_dict.update( {"risk_value": jmespath.search("attributes.srlgStructuredValue.riskValue", srlg)})

            srlg_dict = {id: sub_dict}

            srlg_risk_info_list.append(srlg_dict)

        return_dict = {"srlg_risk_info" : srlg_risk_info_list}

        return return_dict



    @staticmethod
    def node_parser(node_list):
        """
        Parses JSON Fiber information into indexable dictionary entries. This
        typically feeds into the fiber_diff function to be tested against the
        intended config. (not yet)
        """
        pp = pprint.PrettyPrinter(indent=2)

        return_dict = {}

        for node in node_list:
            acc_id = jmespath.search("attributes.accessIdentifier", node)
            type_group = jmespath.search("attributes.typeGroup", node)  # for 6.x
            if acc_id == "SHELF-1":
                id = jmespath.search("id", node)
            # elif acc_id == "OSRP0-1-1":
            #     id = jmespath.search("attributes.identifiers[0].networkConstructId", node)
            elif type_group == "PN6x" or type_group == "PN10x":
                id = jmespath.search("id", node)
            else:
                continue
            return_dict.update({jmespath.search("attributes.name", node) : id})

        if (return_dict == {}):
            return_dict = {"Unknown": "-1"}

        return return_dict

    @staticmethod
    def srlg_format_parser(srlg_format_list):
        """
        Parses JSON Fiber information into indexable dictionary entries. This
        typically feeds into the fiber_diff function to be tested against the
        intended config. (not yet)
        """
        return_dict = {}

        # For each SRLG structure item, pull startPos and length
        for item in srlg_format_list:

            #Create a sub_dictionary for startPos and length
            sub_dict = {}

            sub_dict.update({"startPos": jmespath.search("startPos", item)})
            sub_dict.update({"length": jmespath.search("length", item)})

            struct_dict = {jmespath.search("name", item): sub_dict}

            # Append dictionary to return list
            return_dict.update(struct_dict)

        return return_dict


    @staticmethod
    def srlg_struct_diff(int_struct_list, run_struct_dict):
        """
        Uses set theory to determine the import/export route-targets that
        should be added or deleted. Only differences are captured, which helps
        Ansible achieve idempotence when making configuration updates.
        """
        return_list = []
        for int_struct in int_struct_list:
            # Copy benign parameters from intended config
            length = int_struct['length']
            start_pos = int_struct['startPos']

            # If the intended VRF exists in the running config
            run_struct = run_struct_dict.get(str(int_struct['name']))

            if run_struct:
                # Check the values
                if length != run_struct['length']:
                    return_list = int_struct_list
                if start_pos != run_struct['startPos']:
                    return_list = int_struct_list
            else:
                return_list = int_struct_list

        if return_list == []:
            needed_srlg_format_changes = False
        else:
            needed_srlg_format_changes = True

        return needed_srlg_format_changes

    @staticmethod
    def srlg_risks_parser(srlg_risks_list):
        """
        Parses JSON Fiber information into indexable dictionary entries. This
        typically feeds into the fiber_diff function to be tested against the
        intended config. (not yet)

        """
        return_dict = {}

        # For each SRLG structure item, pull startPos and length
        for item in srlg_risks_list:

            #Create a sub_dictionary for startPos and length
            sub_dict = {}

            sub_dict.update({"id": jmespath.search("id", item)})
            sub_dict.update({"value": jmespath.search("attributes.value", item)})
            risk_dict = {jmespath.search("attributes.name", item) : sub_dict}

            # Append dictionary to return list
            return_dict.update(risk_dict)

        return return_dict


    @staticmethod
    def srlg_risks_diff(int_risks_list, run_risks_dict):
        """
        This function determines the difference between intended SRLG risk types and
        running SRLG risk types.  Both are passed in.

        First we determine if there are any SRLG risk types with an incorrect value.
        Currently, put and patch are not supported so we will delete the risk type and
        re-add it with the correct value.

        Any intended risk type not existing in the running config will be added.

        Lastly, any risk type that exists in the running config but not the intended config
        will be deleted.

            Sample delete:
            {
                "id": "riskType::ROADM_Degree",
                "type": "riskType"
            },

            Sample create:
            {
                "type": "riskType",
                "attributes": {
                    "name": "ROADM Degree",
                    "value": "2"
                }
            },

        return_dict will contain any items to be deleted or created.  (Deletions must be done first
        in case a value was incorrect in the running config and must be deleted and added correctly)
        """
        return_dict = {}

        delete_risks_list = []
        create_risks_list = []

        # First check if values of running risk types are correct (versus intended)
        # If the running value is incorrect, the risk type should be deleted and re-added
        # with the correct type.  If the running value is correct, it can be ignored
        #
        # If the intended risk is not found in the running config, it should be created.

        for risk in int_risks_list:
            # If the intended risk type exists in the running config
            run_risk = run_risks_dict.get(str(risk['name']))

            if run_risk:
                # Check the values
                if run_risk['value'] != risk['value']:
                    #values not equal - first delete the risk then add it with correct value

                    body_dict = {"type":"riskType", "id":run_risk['id']}
                    delete_risks_list.append(body_dict)

                    sub_dict = {"name": risk['name'], "value":risk['value']}
                    create_dict = {"type": "riskType", "attributes": sub_dict}
                    create_risks_list.append(create_dict)
            else:
                create_dict = {"type": "riskType"}
                sub_dict = {"name": risk['name']}
                sub_dict.update({"value": risk['value']})
                create_dict.update({"attributes": sub_dict})

                create_risks_list.append(create_dict)

        #Now we need to delete any risks from the running config that shouldn't be there
        running_risks_list = list(run_risks_dict.keys())

        intended_risks_list = []
        for risk in int_risks_list:
            intended_risks_list.append(risk['name'])

        risks_to_delete = list(set(running_risks_list)- set(intended_risks_list))

        for del_risk in risks_to_delete:
            body_dict = {"type": "riskType"}
            body_dict.update({"id": "riskType::" + del_risk})
            delete_risks_list.append(body_dict)

        return_dict = {"delete": delete_risks_list}
        return_dict.update({"create": create_risks_list})

        return return_dict

    @staticmethod
    def srlg_regions_parser(srlg_regions_list):
        """
        Parses JSON Fiber information into indexable dictionary entries. This
        typically feeds into the fiber_diff function to be tested against the
        intended config. (not yet)

        """
        return_dict = {}

        # For each item, pull region and value
        for item in srlg_regions_list:

            id = jmespath.search("id", item)
            value = jmespath.search("attributes.value", item)
            sub_dict = { "id" : id }
            sub_dict.update({ "value" : value })

            # Append dictionary to return list
            return_dict.update({ jmespath.search("attributes.name", item) : sub_dict })

        return return_dict


    @staticmethod
    def srlg_regions_diff(int_regions_list, run_regions_dict):
        """
        This function determines the difference between intended SRLG regions and
        running SRLG regions.  Both are passed in.

        First we determine if there are any SRLG regions with an incorrect value.
        Currently, put and patch are not supported so we will delete the region and
        re-add it with the correct value.

        Any intended region not existing in the running config will be added.

        Lastly, any region that exists in the running config but not the intended config
        will be deleted.

        return_dict will contain any items to be deleted or created.  (Deletions must be done first
        in case a value was incorrect in the running config and must be deleted and added correctly)
        """
        return_dict = {}

        delete_regions_list = []
        create_regions_list = []

        # First check if values of running regions are correct (versus intended)
        # If the running value is incorrect, the region should be deleted and re-added
        # with the correct type.  If the running value is correct, it can be ignored
        #
        # If the intended region is not found in the running config, it should be created.

        for region in int_regions_list:
            # If the intended region exists in the running config
            run_region= run_regions_dict.get(str(region['name']))

            if run_region:
                # Check the values
                if run_region['value'] != region['value']:
                    #values not equal - first delete the region then add it with correct value

                    body_dict = {"type":"subNetwork", "id":run_region['id']}
                    delete_regions_list.append(body_dict)

                    sub_dict = {"name": region['name'], "value":region['value']}
                    create_dict = {"type": "subNetwork", "attributes": sub_dict}
                    create_regions_list.append(create_dict)
            else:
                create_dict = {"type": "subNetwork"}
                sub_dict = {"name": region['name']}
                sub_dict.update({"value": region['value']})
                create_dict.update({"attributes": sub_dict})

                create_regions_list.append(create_dict)

        #Now we need to delete any regions from the running config that shouldn't be there
        running_regions_list = list(run_regions_dict.keys())

        intended_regions_list = []
        for region in int_regions_list:
            intended_regions_list.append(region['name'])

        regions_to_delete = list(set(running_regions_list)- set(intended_regions_list))

        for del_region in regions_to_delete:
            body_dict = {"type": "subNetwork"}
            body_dict.update({"id": "subNetwork::" + del_region})
            delete_regions_list.append(body_dict)

        return_dict = {"delete": delete_regions_list}
        return_dict.update({"create": create_regions_list})

        return return_dict

    @staticmethod
    def srlg_pecs_parser(srlg_pecs_list):
        """
        Parses JSON SRLG Risk Type PEC information into indexable dictionary entries.
        This describes which PECs are which SRLG types.

        """
        return_dict = {}

        # For each SRLG structure item, pull startPos and length
        for item in srlg_pecs_list:

            #Create a sub_dictionary for startPos and length
            sub_dict = {}

            # sub_dict.update({"riskType": jmespath.search("riskType", item)})
            # sub_dict.update({"values": jmespath.search("criteria[0].values", item)})
            sub_dict.update({jmespath.search("riskType", item): jmespath.search("criteria[0].values", item)})

            # Append dictionary to return list
            return_dict.update(sub_dict)

        return return_dict


    @staticmethod
    def srlg_pecs_diff(int_pecs_list, run_pecs_dict):
        """
        This function determines whether the PECs associated with the SRLG risk types are
        correct.  If they are not, they are all replaced with the intended PEC codes for ALL
        partNumber risk types.

            Sample of how the filters are added in the PATCH operation:
                "filters": [
                    {
                        "riskType": "Line Module",
                        "criteria": [
                            {
                                "name": "provisionedSpec.partNumber",
                                "values": [
                                    "NTK762EA",
                                    "NTK762MA",
                                    "NTK614AA"
                                ]
                            }
                        ]
                    }
                ]

        """
        return_dict = {}

        filters_list = []
        need_changes = False                #check if values differ from intended
        pp = pprint.PrettyPrinter(indent=2)

        # First check if values of running risk type pecs are correct (versus intended)
        # If any risk type pecs differ in values or risk types are missing or extra,
        # the risk type pecs will be overwritten with the intended risk type pecs.

        for pecs in int_pecs_list:
            # If the intended risk type exists in the running config

            run_pec = run_pecs_dict.get(str(pecs['riskType']))

            if run_pec:
                # Check the values

                if run_pec != jmespath.search("values", pecs):
                    need_changes = True
                    break
            else:
                need_changes = True
                break

        # If need_changes does not already equal True, see if there are any running risk
        # types that are not in the intended risk type pec information.

        if not need_changes:
            for item in run_pecs_dict:
                running_risk_type_in_intended = False
                for pec in int_pecs_list:
                    if pec['riskType'] == item:
                        running_risk_type_in_intended = True
                if not running_risk_type_in_intended:
                    need_changes = True
                    break


        # Create the filters for the risk type pecs.
        if need_changes:
            for pecs in int_pecs_list:

                #values not equal - create sub-component of filters
                criteria = []                             #create criteria list
                sub_dict = {"name": "provisionedSpec.partNumber"}
                sub_dict.update({"values": pecs['values']})
                criteria.append(sub_dict)

                body_dict = {"riskType":pecs['riskType']}
                body_dict.update({"criteria":criteria})

                filters_list.append(body_dict)


        return_dict = {"filters": filters_list}
        return return_dict

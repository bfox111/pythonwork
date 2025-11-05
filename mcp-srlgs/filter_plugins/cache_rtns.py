#!/usr/bin/env python
"""
Author: Barbara A. Fox <bfox@ciena.com>

File contains python routines that pull information from MCP and write it that information
to other files for use in Ansible playbooks.  These routines should be run periodically.
Some routines have been tested in the test directory.  Same output for which this code can
be found in tests/data with the routine name and .json appended.  This is because we have a
tendency to not be backwards compatible so you can diff the command response data to find 
errors.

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
        return {
            'get_all_nodes': FilterModule.get_all_nodes,
            'get_all_srlgs': FilterModule.get_all_srlgs,
            'get_all_fres': FilterModule.get_all_fres,
            'get_all_tpes': FilterModule.get_all_tpes,
            'get_all_fibers': FilterModule.get_all_fibers
        }


    @staticmethod
    def get_all_tpes(token, server):
        """
        Makes the REST calls and gets all the TPE information (which is returned in 
        multiple responses.)  The data is parsed and stored in files.  The TPE is the
        IP interface.  The files created (in the data directory) are:

            tpe_info_by_id.json:   SRLGs assigned to IP interface, indexable by IP interface id
            tpe_info_by_name.json: SRLGs assigned to IP interface, indexable by IP interface name
            srlg_data.json:        SRLG information, riskType, node on which it is assigned, and location

        """

        more_data = True
        url = server + '/nsi/api/search/tpes?resourceState=planned%2Cdiscovered%2CplannedAndDiscovered&namedQuery=tpesWithSrlg&content=detail&limit=20&include=srlgs'
        btoken = 'bearer ' + token
        tauth = {'Authorization' : btoken }


        tpes_dict = {}
        srlgs_dict = {}
        all_srlg_list = []
        new_srlgs_list = []
        tpes_list = []

        with open('data/id_to_node.json') as json_file:
            id_to_node = json.load(json_file)

        # While there are more TPEs to process

        while (more_data):
            r = requests.get(url, headers=tauth, verify = False)
            answer = r.json()

            tpe_list = answer['data']    # tpe     
            
            # if no SRLGs defined, remove all files that this routine has created

            if len(tpe_list) == 0:
                if os.path.exists("data/tpe_info_by_id.json"):
                    os.remove("data/tpe_info_by_id.json")
                if os.path.exists("data/tpe_info_by_name.json"):
                    os.remove("data/tpe_info_by_name.json")
                if os.path.exists("data/srlg_data.json"):
                    os.remove("data/srlg_data.json")
            else:

                srlg_risk_list = answer['included'][0]

                # For each TPE returned

                for tpe in tpe_list:

                    # Only check IP interfaces that have srlgs assigned
                    if 'srlg' not in tpe['attributes']:
                        continue
                    
                    # Get the TPE id
                    id = jmespath.search("id", tpe)

                    # Get the list of SRLGS on this TPE
                    if 'srlg' in tpe['attributes']:
                        srlg_list = jmespath.search("attributes.srlg", tpe)

                        # First get the new unique SRLGs.  We will use this list
                        # to pull data from the includes

                        new_srlgs_list = list(set(srlg_list) - set(all_srlg_list))
                        # Get information for each new SRLG - should probably do search
                        # for the srlg in the new list but oh well
                        for srlg_value in new_srlgs_list:
                            srlg_info = [item for item in srlg_risk_list if item.get('id')==srlg_value][0]
                            sub_dict = { "region" : jmespath.search("attributes.Region", srlg_info)}
                            sub_dict.update({ "riskType" : jmespath.search("attributes.riskType", srlg_info)})
                            sub_dict.update({ "riskValue" : jmespath.search("attributes.riskValue", srlg_info)})
                            srlgs_dict.update({ srlg_value : sub_dict})

                        #Save all unique SRLG instances
                        all_srlg_list = all_srlg_list + new_srlgs_list
                    else:
                        srlg_list = []

                    # Get node and IP interface name
                    node = jmespath.search("attributes.identifiers[0].networkConstructId", tpe)
                    node_name = id_to_node[node]
                    intf_name = jmespath.search("attributes.locations[0].interfaceName", tpe)

                    # Save all information for this TPE in dicts

                    sub_dict = {"srlgs" : srlg_list}
                    sub_dict.update( { "name" : node_name } )
                    sub_dict.update( { "interface" : intf_name } )

                    tpe_dict = {"id" : id}
                    tpe_dict.update({ "values" : sub_dict})
                    tpes_list.append(tpe_dict)

            # The SRLG info is also in here - let's pull it out and get
            # details about each SRLG

            if 'links' not in answer:
                more_data = False
            elif 'next' not in answer['links']:
                more_data = False
            else:
                url = answer['links']['next']

        # So now I have all the srlg numbers in a list and their risk/region information in a dict.
        # Now I need to know what piece of hardware in the network they've been assigned to.
        # For that, I need to make another call to MCP.  Then I'm going to take that information and
        # add it to the sub dictionary for the SRLG.  Then I'll write it to the file.

        for srlg in all_srlg_list:

            url= server + '/ifd/api/srlg/' + srlg + '/assignmentDetails?srlgType=manual,auto'

            r = requests.get(url, headers=tauth, verify = False)
            answer = r.json()

            sub_dict = srlgs_dict[srlg]

            info = answer['data']['assignmentDetails']
            if 'auto' in info:
                rt = jmespath.search("auto.assignedResources[0].resourceType", info)
                id = jmespath.search("auto.assignedResources[0].resourceIds[0]", info)

                if rt == "networkConstructs":
                    sub_dict.update ( { "name" : id_to_node[id]})
                elif rt == "equipment":
                    name = id.split('::')
                    sub_dict.update( { "name" : id_to_node[name[0]] + "::" + name[1]})
            elif 'manual' in info:
                sub_dict.update( { "name" : "Conduit"+srlg})

            srlgs_dict.update( { srlg : sub_dict } )
                
        with open('data/srlg_data.json', 'w') as outfile:
            json.dump(srlgs_dict, outfile, indent=2)         # sort by SRLG number -baf

        # Now we're going to print all the SRLGs with their data for each FRE

        tpe_id_dict = {}
        tpe_name_dict = {}

        for tpe in tpes_list:
            id = tpe['id']
            sub_dict = tpe['values']
            name = sub_dict['name'] + "::" + sub_dict['interface']  # node name and interface name

            more_srlg_list = []
            for srlg in sub_dict['srlgs']:
                srlg_info = srlgs_dict[srlg]
                more_srlg_info = {"id" : srlg}
                more_srlg_info.update({"riskType": srlg_info['riskType']})
                more_srlg_info.update({"name": srlg_info['name']})
                more_srlg_list.append(more_srlg_info)

            sorted_by_node = sorted(more_srlg_list, key=lambda more_srlg_info: more_srlg_info['name'])
            sub_dict.update({ "srlg_info" : sorted_by_node })

            tpe_id_dict.update({ id : sub_dict })

            sub_dict.pop('name')
            sub_dict.update({"id": id})
            tpe_name_dict.update({ name: sub_dict })

        with open('data/tpe_info_by_id.json', 'w') as outfile:
            json.dump(tpe_id_dict, outfile, indent=2)

        with open('data/tpe_info_by_name.json', 'w') as noutfile:
            json.dump(tpe_name_dict, noutfile, indent=2)

        return tpes_dict


    @staticmethod
    def get_all_fres(token, server):
        """
        Makes the REST calls and gets all the node information (which is returned in 
        multiple responses.)  The data is parsed and returned as TID and MCP ID
        """
        pp = pprint.PrettyPrinter(indent=2)

        more_data = True
        url = server+'/nsi/api/search/fres?include=expectations,tpes,networkConstructs&serviceClass=IP&sortBy=name'
        btoken = 'bearer ' + token
        tauth = {'Authorization' : btoken }

        # curl --location --request GET 'https://10.135.6.91/nsi/api/networkConstructs' \
        # --header 'Authorization: bearer 4431a349b87dd4a04005' \
        # --data-raw ''

        fres_dict = {}
        srlgs_dict = {}
        all_srlg_list = []
        fres_list = []

        with open('data/id_to_node.json') as json_file:
            id_to_node = json.load(json_file)

        # While there are more FREs to process

        while (more_data):
            r = requests.get(url, headers=tauth, verify = False)
            answer = r.json()


            fre_list = answer['data']
            print(len(fre_list))

            # For each FRE returned

            for fre in fre_list:

                if 'srlg' not in fre['attributes']:
                    continue
                
                # Get the FRE id
                id = jmespath.search("id", fre)

                # Get the list of SRLGS on this FRE
                if 'srlg' in fre['attributes']:
                    srlg_list = jmespath.search("attributes.srlg", fre)

                    #Save all unique SRLG instances
                    all_srlg_list = all_srlg_list + list(set(srlg_list) - set(all_srlg_list))
                else:
                    srlg_list = []

                # Get the endpoints and get the readable name - node name, port id for both ends
                endpoints = jmespath.search("relationships.partitionFres.data", fre)
                readable_endpts = []

                for endpt in endpoints:
                    port = jmespath.search("id", endpt)
                    if "::" in port:
                        node_port = port.split('::')
                        node = id_to_node[node_port[0]]
                        readable_endpts.append(node + "::" + node_port[1])

                # Save all information for this FRE in dicts

                sub_dict = {"srlgs" : srlg_list}
                sub_dict.update( { "name" : readable_endpts[0] + "-" + readable_endpts[1] } )
                fre_dict = {"id" : id}
                fre_dict.update({ "values" : sub_dict})
                fres_list.append(fre_dict)

            if 'links' not in answer:
                more_data = False
            elif 'next' not in answer['links']:
                more_data = False
            else:
                url = answer['links']['next']

        # So now I'm going to parse the SRLG values (hardcoding it) to determine region, riskType, value.

        for srlg in all_srlg_list:
            sub_dict = { "riskValue" : (int(srlg) & 0xFFFFF) }
            rtype = (int(srlg) & 0xF00000) >> 20
            region = (int(srlg) & 0x1F000000) >> 24
            if rtype == 1:
                risk_type = "Photonic Node"
            elif rtype == 2:
                risk_type = "ROADM Degree"
            elif rtype == 3:
                risk_type = "Add/Drop Bank"
            elif rtype == 6:
                risk_type = "Line Card"

            sub_dict.update( { "riskType": risk_type})
            sub_dict.update( { "region" : region})
            url= server + '/ifd/api/srlg/' + srlg + '/assignmentDetails?srlgType=manual,auto'
            r = requests.get(url, headers=tauth, verify = False)
            answer = r.json()
            info = answer['data']['assignmentDetails']
            if 'auto' in info:
                rt = jmespath.search("auto.assignedResources[0].resourceType", info)
                id = jmespath.search("auto.assignedResources[0].resourceIds[0]", info)

                if rt == "networkConstructs":
                    sub_dict.update ( { "name" : id_to_node[id]})
                elif rt == "equipment":
                    name = id.split('::')
                    sub_dict.update( { "name" : id_to_node[name[0]] + "::" + name[1]})
            elif 'manual' in info:
                sub_dict.update( { "name" : "Conduit"+srlg})

            srlgs_dict.update( { srlg : sub_dict } )
                
        with open('data/srlg_data.json', 'w') as outfile:
            json.dump(srlgs_dict, outfile, indent=2)

        # Now we're going to print all the SRLGs with their data for each FRE

#        for key, value in fres_dict:

        fre_id_list = []
        fre_name_list = []

        for fre in fres_list:
            id = fre['id']
            sub_dict = fre['values']
            name = sub_dict['name']
            more_srlg_list = []
            for srlg in sub_dict['srlgs']:
                srlg_info = srlgs_dict[srlg]
                more_srlg_info = {"id" : srlg}
                more_srlg_info.update({"riskType": srlg_info['riskType']})
                more_srlg_info.update({"name": srlg_info['name']})
                more_srlg_list.append(more_srlg_info)
            sub_dict.update({"srlg_info" : more_srlg_list})


            id_sub_dict = dict(sub_dict)
            fre_id_list.append( { id : id_sub_dict})

            sub_dict.pop('name')
            sub_dict.update({"id": id})
            fre_name_list.append({name: sub_dict})

        with open('data/fre_info_by_id.json', 'w') as outfile:
            json.dump(fre_id_list, outfile, indent=2)


        with open('data/fre_info_by_name.json', 'w') as noutfile:
            json.dump(fre_name_list, noutfile, indent=2)

        return fres_dict


    @staticmethod
    def get_all_nodes(token, server):
        """
        Makes the REST calls and gets all the node information (which is returned in 
        multiple responses.)  The data is parsed and returned as TID and MCP ID
        """
        pp = pprint.PrettyPrinter(indent=2)

        more_data = True
        url = server + '/nsi/api/networkConstructs'
        btoken = 'bearer ' + token
        tauth = {'Authorization' : btoken }

        # curl --location --request GET 'https://10.135.6.91/nsi/api/networkConstructs' \
        # --header 'Authorization: bearer 4431a349b87dd4a04005' \
        # --data-raw ''

        node_to_id = {}
        id_to_node = {}

        while (more_data):

            r = requests.get(url, headers=tauth, verify = False)
            answer = r.json()

            node_list = answer['data']
            print(len(node_list))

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
                node_to_id.update({ jmespath.search("attributes.name", node) : id })
                id_to_node.update({ id : jmespath.search("attributes.name", node) })

            if 'links' not in answer:
                more_data = False
            elif 'next' not in answer['links']:
                more_data = False
            else:
                url = answer['links']['next']

        return_dict = {'node_to_id' : node_to_id }
        return_dict.update({'id_to_node' : id_to_node})

        # Because I don't know how to read cacheable data right now, I'm just going
        # to write this to a file and read it later.  Hopefully, I'll learn how to 
        # read cached data soon.  -baf

        with open('data/node_to_id.json', 'w') as outfile:
            json.dump(node_to_id, outfile, indent=2)

        with open('data/id_to_node.json', 'w') as outfile:
            json.dump(id_to_node, outfile, indent=2)
    
        return return_dict

    # This could also have the loop with next_link.  -baf

    @staticmethod
    def get_all_fibers(fiber_list):
        """
        Parses JSON Fiber information into indexable dictionary entries. This
        typically feeds into the fiber_diff function to be tested against the
        intended config. (not yet)

        change to use the while loop -baf
        """
        return_list = []
        id_to_name_dict = {}
        pp = pprint.PrettyPrinter(indent=2)

        # For each fiber, pull id and linkLabel
        for fiber in fiber_list:
            fiber_id = jmespath.search("id", fiber)
            fiber_name = jmespath.search("attributes.linkLabel", fiber)
            
            # Append dictionary to return list
            return_list.append(fiber_name + "::" + fiber_id)
            id_to_name_dict.update({ fiber_id : fiber_name })

        with open('data/fiber_id_to_label.json', 'w') as outfile:
            json.dump(id_to_name_dict, outfile, indent=2)

        with open('data/fiber_label_to_id.json', 'w') as outfile:
            json.dump(return_list, outfile, indent=2)

        return return_list

    # Currently, this routine isn't used.  I left it in here anyway.
    @staticmethod
    def get_all_srlgs(ip_srlg_list):
        """
        Get all the SRLGs on IP interfaces - see if they've been written to the network.

        I'm going to pull the node and port name, keep the discovered and planned srlg lists.

        I'm also going to union them with a list of SRLGs.  In a later task, I'll pull the info 
        for all the SRLGs and write the info to a file.

        Then I'll go through the IP interfaces again and pull the SRLG info and write that to a file.
        """
        pp = pprint.PrettyPrinter(indent=2)

        return_dict = {}

        ip_interfaces_list = []
        srlg_list = []

        # Because I don't know how to read cacheable data right now, I wrote this 
        # data so I could read it now.  Hopefully, I'll figure out how to read and
        # write cached data.  -baf

        with open('data/id_to_node.json') as json_file:
            id_to_node = json.load(json_file)

        print("Length of ip_srlg_list : ", len(ip_srlg_list))

        for ip_if in ip_srlg_list:

            id = jmespath.search("resourceId", ip_if)
            location = id.split('::')
            node = id_to_node[location[0]]

            ip_if_info = { node : location[1]}

            discovered_srlgs = jmespath.search("discoveredSrlgs", ip_if)  
            planned_srlgs = jmespath.search("plannedSrlgs", ip_if)
            ip_if_info.update( {"discovered" : discovered_srlgs }) 
            ip_if_info.update( {"planned" : planned_srlgs })

            #Save all unique SRLG instances
            srlg_list = srlg_list + list(set(discovered_srlgs) - set(srlg_list))
            srlg_list = srlg_list + list(set(planned_srlgs) - set(srlg_list))

            ip_intf_dict = { id : ip_if_info }
            ip_interfaces_list.append(ip_intf_dict.copy())

        return_dict = {"srlgs" : srlg_list}
        return_dict.update( { "ipifs" : ip_interfaces_list } )

        return return_dict

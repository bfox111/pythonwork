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
            'parse_external_srlgs': FilterModule.parse_external_srlgs,
            'get_fiber_from_tids': FilterModule.get_fiber_from_tids,
            'get_srlg_list': FilterModule.get_srlg_list,
            'parse_srlg_list_on_fiber': FilterModule.parse_srlg_list_on_fiber
           
        }

    @staticmethod
    def parse_external_srlgs(srlg_results):
        """
        Get list of SRLGs that have been allocated from the External Conduit pool.

        """
        srlg_list = []
        for srlg in srlg_results:
            id = jmespath.search("id", srlg)
            label = jmespath.search("attributes.label", srlg)
            srlg_list.append({ id : label })


        pp = pprint.PrettyPrinter(indent=2)

        return srlg_list

    @staticmethod
    def get_fiber_from_tids(ignore, nodeA, rlaA, nodeZ, rlaZ):

        # list of fibers was created with get_all_fibers
        # if it does not exist, you must run that playbook
        # if it hasn't run in a long time, you should probably
        # run it again.  Check the date on data/fibers_label_to_id.json

        fiber_list = []

        with open('data/fiber_label_to_id.json') as json_file:
            label_to_id_list = json.load(json_file)

        # Each tuple has linkLabel and fiber id.  Parse linkLabel into A and Z ends
        for fiber in label_to_id_list:
            fiber_info = fiber.split("::")
            label = fiber_info[0]
            id = fiber_info[1]
            endpts = label.split(",")
         
            if ((nodeA in endpts[0]) and (rlaA in endpts[0]) and (nodeZ in endpts[1]) and (rlaZ in endpts[1])):
                fiber_list.append(id)
            elif ((nodeA in endpts[1]) and (rlaA in endpts[1]) and (nodeZ in endpts[0]) and (rlaZ in endpts[0])):
                fiber_list.append(id)

        return fiber_list

    @staticmethod
    def parse_srlg_list_on_fiber(srlg_results):
        """
        Get list of SRLGs that have been allocated from the External Conduit pool.

        """
        srlg_list = jmespath.search("attributes.srlg", srlg_results)
        if srlg_list is None:
            srlg_list = []

        return srlg_list

    @staticmethod
    def get_srlg_list(srlg_results):
        """
        Get list of SRLGs that have been allocated from the External Conduit pool.

        """
        all_srlg_list = []

        for srlg in srlg_results:
            all_srlg_list.append(jmespath.search("id", srlg))

        return all_srlg_list


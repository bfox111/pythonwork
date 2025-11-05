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


        """
        Parses JSON Fiber information into indexable dictionary entries. This
        typically feeds into the fiber_diff function to be tested against the
        intended config. (not yet)

        change to use the while loop -baf
        """
        return_dict = {}

        # For each fiber, pull id and linkLabel
        for fiber in fiber_list:
            fiber_id = jmespath.search("id", fiber)
            fiber_name = jmespath.search("attributes.linkLabel", fiber)
            fiber_dict = "{fiber_name: fiber_id}"

            # Append dictionary to return list
            return_dict.update(fiber_dict)

        with open('data/fiber_label_to_id.json', 'w') as outfile:
            json.dump(return_dict, outfile, indent=2)

        return return_dict


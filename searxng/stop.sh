#!/bin/bash
# [x] trick: the pattern must not match this script's own command line
pkill -f '[s]earx.webapp'
pkill -f '[a]dapter.py'
true

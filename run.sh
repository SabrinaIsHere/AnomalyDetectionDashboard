# This is kind of cursed but I'm forced to do this bc nixos hates numpy for whatever reason
# NOTE: This is specifically for nixos! Unless you cannot get the capability command to work, avoid this!

sudo LD_LIBRARY_PATH=$LD_LIBRARY_PATH PYTHONPATH=$PYTHONPATH flask --app anomaly_detector run 

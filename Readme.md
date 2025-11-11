# ROS_bag_Data_Process
> A Python task for extracting images and non-image data from ROS bag files.

## Usage
1. Clone the repository at any dir available.
```bash
git clone https://github.com/KiRorY/ROS_bag_Data_Process.git
cd ROS_bag_Data_Process
```

2. Install required packages (If python=3.12.12):
```bash
pip install -r requirement.txt
```

Since I only test on the certain version of Python, you can manually install the packages:
```bash
pip install rosbags numpy pandas opencv-python lz4 zstandard
```

3. Run the python
```bash
python main.py
```

## Structure
```bash
.
├── bag_data
│   └── *.bag
├── output_data
│   ├── csv
│   └── images
├── bagProcessModule.py
├── main.py
├── Readme.md
└── requirements.txt
```

Folder `bag_data` is where .bag file should be put in.`output_data` will be automatically created by the program.

## Dependencies & References

### rosbags Library
This code uses [rosbags](https://gitlab.com/ternaris/rosbags) to process bag file. This library is easy to handle both ROS1 and ROS2 bag files. Here is the  **Documentation**: https://ternaris.gitlab.io/rosbags/

### Message Types
To extract images from bag files, I referenced the ROS1 type field definitions from the [common_msgs documentation](http://wiki.ros.org/common_msgs). The following message types are used in this task:
- `sensor_msgs/Image`
- `sensor_msgs/CompressedImage`
import csv
import cv2
import numpy as np
from pathlib import Path
from rosbags.highlevel import AnyReader

# The type definitions is comming from ROS1 API documentation
# Can be also found by using rosbag tools.
# TODO: Not sure if there are other image msg types.
IMAGE_MSG_TYPES = ['sensor_msgs/msg/Image']
COMPRESSED_IMAGE_MSG_TYPES = ['sensor_msgs/msg/CompressedImage']

def __get_msg_fields(msg, prefix=''):
    # Recursively extract and flatten nested message fields
    fields = {}
    
    if hasattr(msg, '__annotations__'):
        for field_name in msg.__annotations__.keys():
            value = getattr(msg, field_name, None)
            if prefix:
                full_name = f"{prefix}{field_name}" 
            else:
                full_name = field_name

            # Skip type fields, this only indicate type of data
            if field_name == '__msgtype__':
                continue
            
            if hasattr(value, '__annotations__'):
                nested_fields = __get_msg_fields(value, prefix=f"{full_name}.")
                fields.update(nested_fields)
            elif isinstance(value, (list, tuple)) and len(value) > 0 and hasattr(value[0], '__annotations__'):
                fields[full_name] = str(value)
            else:
                fields[full_name] = value
    
    return fields

def __process_image_message(msg, connection, timestamp, image_output_path):
    try:
        topic_name = connection.topic.replace('/', '_').strip('_')
        
        # Reshape the raw img data
        # TODO: Any other encoding types?
        if msg.encoding == 'bgr8':
            cv_image = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, -1)
        elif msg.encoding == 'rgb8':
            cv_image = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, -1)
            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGB2BGR)
        elif msg.encoding == 'rgba8':
            cv_image = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, 4)
            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_RGBA2BGR)
        elif msg.encoding == 'bgra8':
            cv_image = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, 4)
            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGRA2BGR)
        elif msg.encoding == 'mono8':
            cv_image = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width)
        elif msg.encoding == 'mono16':
            cv_image = np.frombuffer(msg.data, dtype=np.uint16).reshape(msg.height, msg.width)
        else:
            print(f"Unsupported encoding: {msg.encoding}")
            return

        image_filename = f"{topic_name}_{timestamp}.png"
        cv2.imwrite(str(image_output_path / image_filename), cv_image)
    except Exception as e:
        print(f"Error converting image from topic {connection.topic}: {e}")

def __process_compressed_image_message(msg, connection, timestamp, image_output_path):
    try:
        topic_name = connection.topic.replace('/', '_').strip('_')
        np_arr = np.frombuffer(msg.data, np.uint8)
        cv_image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        image_filename = f"{topic_name}_{timestamp}.png"
        cv2.imwrite(str(image_output_path / image_filename), cv_image)
    except Exception as e:
        print(f"Error converting compressed image from topic {connection.topic}: {e}")

def __process_non_image_message(msg, connection, csv_output_path, csv_writers, csv_files, csv_headers):
    topic_name = connection.topic.replace('/', '_').strip('_')
    new_cvs_data = __get_msg_fields(msg)
    
    # Filter out __msgtype__ fields, so that cvs file will not contain them
    filtered_row_data = {}
    for k, v in new_cvs_data.items():
        if '__msgtype__' not in k:
            filtered_row_data[k] = v
    
    if not filtered_row_data:
        print(f"Warning: No fields extracted from {connection.topic}")
        return
    
    if connection.topic not in csv_writers:
        csv_file_path = csv_output_path / f"{topic_name}.csv"
        f = open(csv_file_path, 'w', newline='', encoding='utf-8')
        csv_files[connection.topic] = f
        csv_headers[connection.topic] = list(filtered_row_data.keys())
        
        writer = csv.DictWriter(f, fieldnames=csv_headers[connection.topic])
        writer.writeheader()
        csv_writers[connection.topic] = writer
    else:
        current_keys = set(filtered_row_data.keys())
        existing_keys = set(csv_headers[connection.topic])
        if current_keys != existing_keys:
            new_keys = current_keys - existing_keys
            csv_headers[connection.topic].extend(new_keys)

    writer = csv_writers[connection.topic]
    writer.writerow(filtered_row_data)

# External
def ProcessBagFile(bag_path: str, image_output_dir: str, csv_output_dir: str):
    # Create output folders
    bag_path = Path(bag_path)
    image_output_path = Path(image_output_dir) / bag_path.stem
    csv_output_path = Path(csv_output_dir) / bag_path.stem

    image_output_path.mkdir(parents=True, exist_ok=True)
    csv_output_path.mkdir(parents=True, exist_ok=True)
    
    # Initialize
    csv_writers = {}
    csv_files = {}
    csv_headers = {}

    try:
        with AnyReader([bag_path]) as reader:
            for connection, timestamp, rawdata in reader.messages():
                msg = reader.deserialize(rawdata, connection.msgtype)

                # Handle Image messages
                if connection.msgtype == 'sensor_msgs/msg/Image':
                    __process_image_message(msg, connection, timestamp, image_output_path)

                # Handle CompressedImage messages
                elif connection.msgtype == 'sensor_msgs/msg/CompressedImage':
                    __process_compressed_image_message(msg, connection, timestamp, image_output_path)

                # Handle other messages for CSV
                else:
                    __process_non_image_message(msg, connection, csv_output_path, csv_writers, csv_files, csv_headers)

    finally:
        for f in csv_files.values():
            f.close()

    print(f"Finished processing {bag_path.name}")
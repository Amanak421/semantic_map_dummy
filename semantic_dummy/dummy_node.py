import rclpy
from rclpy.node import Node
from rclpy.duration import Duration

# Message imports
from semantic_map_analyzer.srv import WhereIsObjectInMap
from semantic_map_analyzer.msg import ObjectDetection
from visualization_msgs.msg import Marker, MarkerArray
from std_msgs.msg import ColorRGBA, Header
from builtin_interfaces.msg import Time

class SemanticDummyNode(Node):
    def __init__(self):
        super().__init__('semantic_dummy_node')

        # 1. Database - Notice Z is adjusted to keep them on the "ground"
        # but the scale.z will make them look like tall pillars/blocks.
        self.location_database = {
            "car":              {"pos": (15.0, 10.0, 1.0),   "color": ColorRGBA(r=0.0, g=0.0, b=1.0, a=0.5)},
            "red bin":          {"pos": (5.0, 5.0, 1.0),   "color": ColorRGBA(r=1.0, g=0.0, b=0.0, a=0.5)},
            "yellow container": {"pos": (-20.0, -20.0, 1.0), "color": ColorRGBA(r=1.0, g=1.0, b=0.0, a=0.5)},
            "tree":             {"pos": (-5.0, 10.0, 1.0),  "color": ColorRGBA(r=0.0, g=1.0, b=0.0, a=0.5)},
            "person":           {"pos": (13.5, -13.5, 1.0),  "color": ColorRGBA(r=1.0, g=0.5, b=0.5, a=0.5)},
            "house":            {"pos": (-7.0, -7.0, 1.0), "color": ColorRGBA(r=0.5, g=0.3, b=0.1, a=0.5)}
        }

        self.target_frame = "uav1/world_origin"

        # 2. Setup Communication
        self.srv = self.create_service(WhereIsObjectInMap, 'analyze_semantic_map', self.handle_analysis)
        self.publisher_ = self.create_publisher(ObjectDetection, 'semantic_analysis_result', 10)
        self.marker_pub = self.create_publisher(MarkerArray, 'semantic_map_markers', 10)

        # 3. Visualization Loop (1Hz)
        self.timer = self.create_timer(1.0, self.publish_all_places)

        self.get_logger().info(f"Visualizer active on {self.target_frame} with Big Boxes.")

    def create_box_markers(self, name, position, color, marker_id, header):
        markers = []
        
        # --- 1. The Big Box (Cube) ---
        marker_box = Marker()
        marker_box.header = header
        marker_box.ns = "semantic_places"
        marker_box.id = marker_id
        marker_box.type = Marker.CUBE
        marker_box.action = Marker.ADD
        
        # Increased size (meters)
        marker_box.scale.x = 4.0
        marker_box.scale.y = 4.0
        marker_box.scale.z = 4.0
        
        marker_box.color = color
        marker_box.pose.position.x, marker_box.pose.position.y, marker_box.pose.position.z = position
        marker_box.pose.orientation.w = 1.0
        marker_box.lifetime = Duration(seconds=2).to_msg()
        markers.append(marker_box)

        # --- 2. The Black Text Label ---
        marker_text = Marker()
        marker_text.header = header
        marker_text.ns = "semantic_labels"
        marker_text.id = marker_id
        marker_text.type = Marker.TEXT_VIEW_FACING
        marker_text.action = Marker.ADD
        
        marker_text.scale.z = 0.8 # Larger font for the bigger boxes
        
        # Color: Black (R=0, G=0, B=0, A=1)
        marker_text.color = ColorRGBA(r=0.0, g=0.0, b=0.0, a=1.0)
        
        # Offset position higher so it sits above the 2m tall box
        marker_text.pose.position.x = position[0]
        marker_text.pose.position.y = position[1]
        marker_text.pose.position.z = position[2] + 2.0 
        marker_text.pose.orientation.w = 1.0
        
        marker_text.text = name.upper()
        marker_text.lifetime = Duration(seconds=2).to_msg()
        markers.append(marker_text)

        return markers

    def publish_all_places(self):
        marker_array = MarkerArray()
        header = Header()
        header.stamp = Time(sec=0, nanosec=0) # Zero stamp to stop flickering
        header.frame_id = self.target_frame

        for i, (name, data) in enumerate(self.location_database.items()):
            markers = self.create_box_markers(name, data['pos'], data['color'], i, header)
            marker_array.markers.extend(markers)

        self.marker_pub.publish(marker_array)

    def handle_analysis(self, request, response):
        prompt_lower = request.prompt.lower()
        found_key = next((key for key in self.location_database if key in prompt_lower), None)

        result_msg = ObjectDetection()
        result_msg.header.frame_id = self.target_frame
        result_msg.header.stamp = Time(sec=0, nanosec=0)
        
        if found_key:
            pos = self.location_database[found_key]['pos']
            result_msg.object_found = True
            result_msg.label = found_key
            result_msg.pose.position.x, result_msg.pose.position.y, result_msg.pose.position.z = pos
            result_msg.pose.orientation.w = 1.0
            response.success = True
            response.message = f"Identified: {found_key}"
        else:
            result_msg.object_found = False
            response.success = False
            response.message = "Unknown target."

        self.publisher_.publish(result_msg)
        return response

def main(args=None):
    rclpy.init(args=args)
    node = SemanticDummyNode()
    rclpy.spin(node)
    rclpy.shutdown()

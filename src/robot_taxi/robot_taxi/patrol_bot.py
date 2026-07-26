import math

import rclpy
import pdb

from rclpy.node import Node
from rclpy.action import ActionClient
from geometry_msgs.msg import PoseStamped

from nav2_msgs.action import NavigateToPose
from action_msgs.msg import GoalStatus

class PatrolBot(Node):

    def __init__(self):
        super().__init__('patrol_bot')

        self.nav_client = ActionClient(
            self,
            NavigateToPose,
            'navigate_to_pose'
        )

    def create_goal(self, x:float, y:float, yaw:float):
        '''Create a goal for the robot'''

        goal = NavigateToPose.Goal()
        goal.pose = PoseStamped()
        goal.pose.header.frame_id = 'map'
        goal.pose.header.stamp = self.get_clock().now().to_msg()

        goal.pose.pose.position.x = x
        goal.pose.pose.position.y = y
        goal.pose.pose.position.z = 0

        goal.pose.pose.orientation.w = math.cos(yaw / 2.0) 
        goal.pose.pose.orientation.x = 0
        goal.pose.pose.orientation.y = 0
        goal.pose.pose.orientation.z = math.sin(yaw / 2.0) 

        return goal

    def done_navigate(self):
        self.get_logger().info(f'Exectued')

    def navigate_to(self,x:float,y:float,yaw:float):

        pdb.set_trace()

        goal = self.create_goal(x, y, yaw)
        self.get_logger().info(f'Target -> x: {x}, y: {y}, yaw: {yaw}')
        
        send_future = self.nav_client.send_goal_async(goal) #send_goal_async returns Future instance, should send robot to goal


        send_future.add_done_callback(self.done_navigate)
        #rclpy.spin_until_future_complete(self, send_future) # execute until future is complete  



    def run_patrol(self):
        goals = [
            (0.43, -1.8, 1.2), # x y yaw (rad)
            (0.64, 0.58, 2.99),
            (-1.69, 0.44, -1.86),
        ]

        for number, (x, y, yaw) in enumerate(goals, start=1):
            self.get_logger().info(f'Goal # {number} out of {len(goals)}') # logs which goal is being executed

            self.navigate_to(x, y, yaw)
    

# execution
def main():
    rclpy.init()
    node = PatrolBot()

    try:
        node.run_patrol()
    except KeyboardInterrupt:
        node.destroy_node()
        rclpy.shutdown()
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
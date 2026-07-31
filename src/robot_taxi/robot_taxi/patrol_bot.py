import math

import rclpy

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

        goal.pose.pose.position.x = float(x)
        goal.pose.pose.position.y = float(y)
        goal.pose.pose.position.z = float(0.0)

        goal.pose.pose.orientation.w = float(math.cos(yaw / 2.0))
        goal.pose.pose.orientation.x = float(0.0)
        goal.pose.pose.orientation.y = float(0.0)
        goal.pose.pose.orientation.z = float(math.sin(yaw / 2.0))

        return goal

    def done_navigate(self):
        self.get_logger().info(f'Exectued')

    def navigate_to(self,x:float,y:float,yaw:float):
        goal = self.create_goal(x, y, yaw)
        self.get_logger().info(f'Target -> x: {x}, y: {y}, yaw: {yaw}')

        #Check if nav2 server is working
        if not self.nav_client.wait_for_server(timeout_sec=5.0):
            self.get_logger().error('navigate_to_pose action server is not available')
            return

        self.get_logger().info('Sending goal...')
        
        send_future = self.nav_client.send_goal_async(goal) # future reply to the request to start the goal
        rclpy.spin_until_future_complete(self, send_future)

        goal_handle = send_future.result() # contains ClientGoalHandle of the goal, says whether the future is completed -> ie if nav2 accapcted it or not

        self.get_logger().info(f'{type(self.nav_client)}')
        self.get_logger().info(f'{type(send_future.result())}')
        
        # Check if the goal is received by spin_until_future_complete
        if send_future.done():
            self.get_logger().info(f'Goal Accapected, Result: {goal_handle}')
        if not send_future.done():
            self.get_logger().error(f'Goal Rejected, Result: {goal_handle}')

        result_future = goal_handle.get_result_async() # asks goal_handle "tell me the final result for the goal" (as it contains the identity of the goal)
        rclpy.spin_until_future_complete(self, result_future) # result_future is done when Nav2 reaches a termianl state (hopefully reaching the goal)

        if result_future.result().status == GoalStatus.STATUS_SUCCEEDED:
            print("Reached goal")
        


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

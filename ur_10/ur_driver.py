from ark.system.driver.robot_driver import RobotDriver
from ark.tools.log import log
from ark.client.comm_infrastructure.base_node import BaseNode, main
from ark.client.comm_infrastructure.hybrid_node import HybridNode
from arktypes import string_t, joint_state_t
from ark.utils.utils import ConfigPath

# ur rtde related
import rtde.rtde as rtde
import rtde.rtde_config as rtde_config

# misc
import time
import numpy as np
from typing import Dict, Any, List, Optional
import traceback

class UR10Driver(RobotDriver):
    def __init__(
        self,
        component_name: str,
        component_config: Dict[str, Any] = None,
        sim: bool = False,) -> None:

        # initialise
        super().__init__(component_name, component_config, sim)
        IP = self.config['robot_ip']
        PORT = self.config['robot_port']

        # intialise the rtde connection
        self.con_config = rtde_config.ConfigFile("./ur10_rtde_config.xml")
        state_names, state_types = self.con_config.get_recipe("state")
        self.connection = rtde.RTDE(IP, PORT)
        self.connection.connect()

        # to read joint states
        self.connection.send_output_setup(state_names, state_types)

        log.info("UR10 Driver initialized and connected.")

    def check_torque_status(self) -> bool:
        # check if torque is enabled on robot
        log.info("Torque interface not implemented for UR10.")
        pass

    def pass_joint_positions(self, joints: List[str]) -> Dict[str, float]:

        state = self.connection.receive()
        if state is None:
            raise RuntimeError("Failed to receive joint positions from UR10.")
        joint_positions = state.actual_q
        log.info(f"Joint positions received: {joint_positions}")
        

    def pass_joint_velocities(self, joints: List[str]) -> Dict[str, float]:
        # retrieve joint velocities from robot
        raise NotImplementedError

    def pass_joint_efforts(self, joints: List[str]) -> Dict[str, float]:
        # retrieve joint efforts from robot
        raise NotImplementedError

    def pass_joint_group_control_cmd(
        self,
        control_mode: str,
        joints: List[str],
        cmds: Dict[str, float],
            **kwargs) -> None:
        raise NotImplementedError

    def shutdown_driver(self) -> None:
        # shutdown the driver
        log.info("Shutting down UR10 driver.")
        pass

class DriverTestNode(HybridNode):
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("driver_node")
        self.config = config
        self.driver = UR10Driver("ur10", config)
        self.pub = self.create_publisher("joint_state", joint_state_t)
        self.create_stepper(240, self.step)

    def step(self):
        msg = string_t()
        msg.data = f"UR10 Driver Test Message {time.time()}"

        try:
            joint_positions = self.driver.pass_joint_positions(
                ["joint1", "joint2", "joint3", "joint4", "joint5", "joint6"]
            )
            joint_velocities = self.driver.pass_joint_velocities(
                ["joint1", "joint2", "joint3", "joint4", "joint5", "joint6"]
            )

        except Exception as e:
            log.error(f"Error retrieving joint states: {e}")
            traceback.print_exc()
            joint_positions = None
            joint_velocities = None

        if joint_positions is not None:

            joint_state_msg = joint_state_t()
            joint_state_msg.name = list(joint_positions.keys())
            joint_state_msg.position = [joint_positions[name] for name in joint_state_msg.name]
            joint_state_msg.velocity = [joint_velocities[name] for name in joint_state_msg.name]

            self.pub.publish(joint_state_msg)

CONFIG_PATH = "ur10_test.yaml"
if __name__ == "__main__":
    name = "ur10"
    main(DriverTestNode, ConfigPath(CONFIG_PATH).read_yaml())

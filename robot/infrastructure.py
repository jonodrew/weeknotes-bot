import pathlib

import aws_cdk.aws_events_targets
from constructs import Construct

from aws_cdk import aws_lambda as lambda_, Stack, Environment, Duration
from aws_cdk import aws_lambda_python_alpha as python_lambda
from aws_cdk import aws_events as events

class Robot(Construct):
    def __init__(self, scope: Construct, id_: str):
        super().__init__(scope, id_)
        self.robot_lambda = python_lambda.PythonFunction(
            self,
            "RobotLambda",
            runtime=lambda_.Runtime.PYTHON_3_12,
            entry=str(pathlib.Path(__file__).parent.joinpath("runtime").resolve()),
            index="robot.py",
            handler="lambda_handler",
            timeout=Duration.minutes(1),
            retry_attempts=1,
            memory_size=256

        )

class RobotStack(Stack):
    def __init__(
            self,
            scope: Construct,
            id_: str,
            env: Environment
    ):
        super().__init__(scope, id_, env=env)
        robot_schedule = events.Schedule.rate(Duration.minutes(1))
        robot = Robot(self, "Robot")
        check_notifs = events.Rule(
            self,
            "NotificationsRule",
            description="Once-a-minute rule to check notifications",
            enabled=True,
            schedule=robot_schedule,
        )
        check_notifs.add_target(
            aws_cdk.aws_events_targets.LambdaFunction(robot.robot_lambda)
        )

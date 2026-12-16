cmake_minimum_required(VERSION 3.16)
project(carec_interfaces)

find_package(ament_cmake REQUIRED)
find_package(builtin_interfaces REQUIRED)
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/UserIntent.msg"
  "msg/ProposedVelocity.msg"
  "msg/SafeMotionCommand.msg"
  DEPENDENCIES builtin_interfaces
)
ament_export_dependencies(rosidl_default_runtime)

ament_package()

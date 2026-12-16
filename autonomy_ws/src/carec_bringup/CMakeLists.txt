cmake_minimum_required(VERSION 3.16)
project(carec_bringup)

find_package(ament_cmake REQUIRED)
install(PROGRAMS scripts/workspace_smoke DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY launch DESTINATION share/${PROJECT_NAME})

ament_package()

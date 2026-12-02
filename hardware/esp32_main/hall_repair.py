"""Find hjulets hjemmeposition ved hjælp af Hall-sensoren over ESP-NOW."""
from espnow_link import espnow_init
from stepper_motor import stepper_init
from dispenser_controller import controller_init, controller_home

link, wifi = espnow_init()
motor = stepper_init()
state = controller_init()

controller_home(link, motor, state)

import unittest # import unittest python automated test module
import pygame # import pygame python module
from barrier import Barrier # import Barrier class from barrier module

# TestBarrier class testing the green barriers

class TestBarrier(unittest.TestCase):
    def test_size_diminish_one_shot(self): # method testing barriers diminish after one shot
        barrier = Barrier(300,600) # variable storing Barrier object stored at barrier x and y coordinates
        barrier.hit() # calling hit method from barrier.py
        self.assertAlmostEqual(barrier.width, 66 - 66 / 18) # test barrier width diminished
        self.assertAlmostEqual(barrier.height, 33 - 33 / 18) # test barrier height diminished

    def test_colour_change_two_shots(self): # method testing barriers change colour after two shots
        barrier = Barrier(300,600) # variable storing Barrier object stored at barrier x and y coordinates
        for _ in range(2): # for loop repeating hit method twice
            barrier.hit() # calling hit method from barrier.py
        self.assertEqual(barrier.colour, "#3EA521") # test barrier colour change

    def test_half_size_nine_shots(self): # method testing barriers half size after nine shots
        barrier = Barrier(300,600) # variable storing Barrier object stored at barrier x and y coordinates
        group = pygame.sprite.Group(barrier) # variable storing barrier in sprite group so kill() works        
        for _ in range(9): # for loop repeating hit method nine times
            barrier.hit() # calling hit method from barrier.py
        self.assertAlmostEqual(barrier.width, 66 - 66 / 2) # test barrier width is half
        self.assertAlmostEqual(barrier.height, 33 - 33 / 2) # test barrier height is half
        self.assertTrue(barrier.alive()) # test barrier alive        

    def test_destroyed_ten_shots(self): # method testing barriers destroyed after ten hits
        barrier = Barrier(300,600) # variable storing Barrier object stored at barrier x and y coordinates
        group = pygame.sprite.Group(barrier) # variable storing barrier in sprite group so kill() works
        for _ in range(10): # for loop repeating hit method ten times
            barrier.hit() # calling hit method from barrier.py
        self.assertFalse(barrier.alive()) # test barrier destroyed
        self.assertEqual(len(group), 0) # test if sprite group is empty

if __name__ == "__main__": # only run if main file is run directly, not when imported
    unittest.main() # run all the tests in this module


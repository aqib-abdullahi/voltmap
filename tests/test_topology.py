"""
test topology generatio
"""

import unittest
from generator.topology import TopologyGenerator
from generator.settings import GeneratorConfig

class TestTopology(unittest.TestCase):
    
    def test_generation(self):
        
        topology = TopologyGenerator().generate()        
        self.assertGreater(len(topology.substations), 0)
        self.assertGreater(len(topology.feeders), 0)
        self.assertGreater(len(topology.line_segments), 0)
        self.assertGreater(len(topology.poles), 0)
        self.assertGreater(len(topology.transformers), 0)
        self.assertGreater(len(topology.customers), 0)

    def test_every_feeder_has_source(self):
        topology = TopologyGenerator().generate()
        for feeder in topology.feeders:
            self.assertIsNotNone(feeder.source)

    def test_every_line_has_poles(self):
        topology = TopologyGenerator().generate()
        for line in topology.line_segments:
            self.assertGreater(len(line.poles), 0)

    def test_reproducible_generation(self):
        config = GeneratorConfig(random_seed=42)
        first = TopologyGenerator(config).generate()
        second = TopologyGenerator(config).generate()

        self.assertEqual(
            [line.length_m for line in first.line_segments],
            [line.length_m for line in second.line_segments],
        )
        self.assertEqual(
            [customer.load_kW for customer in first.customers],
            [customer.load_kW for customer in second.customers],
        )

    def test_switch_status_semantics(self):
        topology = TopologyGenerator(GeneratorConfig(random_seed=42)).generate()

        open_switches = [switch for switch in topology.switches if switch.status == "OPEN"]
        closed_switches = [switch for switch in topology.switches if switch.status == "CLOSED"]

        self.assertEqual(len(open_switches), 2)
        self.assertEqual(len(closed_switches), 6)
        self.assertTrue(all(switch.normally_closed for switch in topology.switches))

if __name__ == "__main__":
    unittest.main()
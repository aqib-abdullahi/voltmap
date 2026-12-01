"""
VoltMap Generator
Topology generation engine.
Creates an in-memory electrical distribution network.
"""
from .models import (
    Substation,
    Feeder,
    LineSegment,
    Pole,
    Switch,
    Transformer,
    Customer
)
from .ids import IDGenerator
# import config
from . import config
from . import rules
import random
from .settings import GeneratorConfig
from .network import Network

class TopologyGenerator:

    def __init__(self, config=None):
        self.config = config if config is not None else GeneratorConfig()
        self.ids = IDGenerator()
        self.network = Network()
        self._switch_counter = 0
        self._rng = random.Random(self.config.random_seed)

    def generate(self):
        # A generator instance is reusable and every run starts from the same
        # seed and counter state.
        self.ids.reset()
        self.network = Network()
        self._switch_counter = 0
        self._rng.seed(self.config.random_seed)

        for _ in range(self.config.num_substations):
            self._create_substation()

        return self.network
    
    def _create_substation(self):
        substation = Substation(
            id=self.ids.next("SS"),
            name="Distribution Substation",
            voltage_kV=(self.config.substation_voltage_kv),
            location="Synthetic"
        )
        self.network.substations.append(substation)

        for _ in range(self.config.feeders_per_substation):
            self._create_feeder(substation)

    def _create_feeder(self, substation):
        feeder = Feeder(
            id=self.ids.next("F"),
            name="Feeder",
            voltage_kV=self.config.feeder_voltage_kv,
            source=substation,
        )
        substation.feeders.append(feeder)
        self.network.feeders.append(feeder)

        # for _ in range(config.LINE_SEGMENTS_PER_FEEDER):
        #     self._create_line_segment(feeder, i + 1)
        for segment_index in range(self.config.line_segments_per_feeder):
            self._create_line_segment(feeder, segment_index + 1)

    def _create_line_segment(self, feeder, segment_index):
        length = self._rng.randint(
            rules.MIN_LINE_LENGTH,
            rules.MAX_LINE_LENGTH
        )
        line = LineSegment(
            id=self.ids.next("LS"),
            name="Line Segment",
            voltage_kV=self.config.feeder_voltage_kv,
            length_m=length,
            conductor_type="AAC",
            conductor_size_mm2=100
        )
        line.feeder = feeder
        feeder.line_segments.append(line)
        self.network.line_segments.append(line)
        self._create_pole(line, segment_index)
        # for pole_index in range(config.POLES_PER_LINE_SEGMENT):
        #     self._create_pole(line, segment_index, pole_index + 1)        

    def _create_pole(self, line, segment_index):
        pole = Pole(
            id=self.ids.next("P"),
            name="Pole",
            pole_number=self.ids.next("JP"),
            material="Concrete",
            height_m=12,
            installation_year=2021
        )
        # line.terminal_pole = pole
        line.poles.append(pole)
        self.network.poles.append(pole)
        # self._create_switch(pole)
        # pole_index = len(self.poles)
        if segment_index % rules.SECTION_SWITCH_INTERVAL == 0:
            self._create_switch(pole)
        # self._create_transformer(pole)
        if segment_index % rules.TRANSFORMER_INTERVAL == 0:
            self._create_transformer(pole)

    def _create_switch(self, pole):
        self._switch_counter += 1

        # Every 3rd switch is OPEN to model a sectionalized / partially
        # de-energized feeder for research evaluation.
        status = "OPEN" if self._switch_counter % 3 == 0 else "CLOSED"

        switch = Switch(
            id=self.ids.next("SW"),
            name="Load Break Switch",
            switch_type="Load Break Switch",
            status=status,
            normally_closed=True,
            voltage_kV=(self.config.feeder_voltage_kv),
            mounted_on=pole
        )
        pole.mounted_assets.append(switch)
        self.network.switches.append(switch)
    
    def _create_transformer(self, pole):
        transformer = Transformer(
            id=self.ids.next("TR"),
            name="Distribution Transformer",
            rating_kVA=300,
            primary_voltage=11,
            secondary_voltage=0.415,
            vector_group="Dyn11",
            cooling="ONAN",
            mounted_on=pole
        )
        pole.mounted_assets.append(transformer)
        self.network.transformers.append(transformer)

        count = self._rng.randint(
            rules.MIN_CUSTOMERS,
            rules.MAX_CUSTOMERS
        )
        for _ in range(count):
            self._create_customer(transformer)

    def _create_customer(self, transformer):
        customer_type = self._rng.choice(list(rules.CUSTOMER_LOADS.keys()))
        low, high = rules.CUSTOMER_LOADS[customer_type]
        load = round(self._rng.uniform(low, high), 2)
        customer = Customer(
            id=self.ids.next("C", width=4),
            name="Customer",
            customer_type=customer_type,
            load_kW=load,
            transformer=transformer
        )
        transformer.customers.append(customer)
        self.network.customers.append(customer)
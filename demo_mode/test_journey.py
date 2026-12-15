"""Visible demonstration of the same single-session customer journey as pytest."""

from utils.customer_journey import CustomerJourney, JourneyReporter


def test_tc01_to_tc12_customer_journey_demo(journey_driver, test_data):
    """Demonstrate the 12 customer journey stages without resetting browser state."""
    reporter = JourneyReporter(journey_driver, test_data)
    journey_driver._journey_reporter = reporter
    CustomerJourney(journey_driver, test_data, reporter).execute()

    assert reporter.status == "Passed"
    assert all(stage["status"] == "Passed" for stage in reporter.stages)

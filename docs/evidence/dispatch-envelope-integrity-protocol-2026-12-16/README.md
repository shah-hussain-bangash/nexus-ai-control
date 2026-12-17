# Frozen malformed-envelope queue-progress regression

Baseline product b1446b761433e6b5e4e0bcd75f51127e37aa7c4b. Three approved malformed stored-envelope shapes: missing action,array,null. Direct fixture mutation represents stored-state corruption,not API admission or authentication bypass. Expect the invalid oldest row to be blocked with no effect and original approval/hash preserved,then next independently approved purchase to verify once. Assert actual synthetic receiver rows and audit events.

Freeze/push before baseline. Preserve baseline failures and use these exact bytes for the permanent regression. No primary database/schema/settings/services/credentials,paid resource,merge or deployment. New product source requires its own CI/image evidence;older results retain their exact source/date. Both image holds and independent human/customer/production gates remain pending.

from app.intents import extract_intent
from app.design import design_architecture
from app.generator import generate_app_config
from app.validator import validate_config, repair_config
from app.runtime import simulate_runtime
from app.eval import evaluate_dataset

prompt = 'Build a CRM with login, contacts, dashboard, role-based access, and premium plan with payments. Admins can see analytics.'
intent = extract_intent(prompt)
arch = design_architecture(intent)
config = generate_app_config(intent, arch)
report = validate_config(config)
print('valid before repair', report.valid)
config_repaired = repair_config(config)
report2 = validate_config(config_repaired)
print('valid after repair', report2.valid)
print('runtime valid', simulate_runtime(config_repaired).valid)
summary = evaluate_dataset()
print('evaluation total', summary['total'], 'success_rate', summary['success_rate'])

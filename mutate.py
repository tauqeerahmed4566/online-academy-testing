import subprocess, sys

original = open('app.py').read()

mutants = [
    ("Home route changed", "@app.route('/')", "@app.route('/home-mutant')"),
    ("Courses route changed", "@app.route('/courses')", "@app.route('/course-mutant')"),
    ("Head login route changed", "@app.route('/login/head'", "@app.route('/login/head-mutant'"),
    ("Teacher register route changed", "@app.route('/register/teacher'", "@app.route('/register/teacher-mutant'"),
    ("Chatbot route changed", "@app.route('/api/chat'", "@app.route('/api/chat-mutant'"),
    ("Phone error message changed", "Phone number must contain only digits", "Phone number is wrong"),
    ("Phone length limit changed", "10 <= len(digits) <= 13", "10 < len(digits) < 13"),
    ("Login route changed", "@app.route('/login')", "@app.route('/login-mutant')"),
    ("Book demo route changed", "@app.route('/book-demo'", "@app.route('/book-demo-mutant'"),
    ("Logout route changed", "@app.route('/logout')", "@app.route('/logout-mutant')"),
]

killed = 0
for name, old, new in mutants:
    if old not in original:
        print(name, ": SKIPPED (code not found)")
        continue
    open('app.py', 'w').write(original.replace(old, new, 1))
    result = subprocess.run([sys.executable, '-m', 'unittest', 'test_app', 'test_more', 'test_more2', 'test_more3'],
                            capture_output=True, text=True)
    open('app.py', 'w').write(original)
    if result.returncode != 0:
        killed += 1
        print(name, ": KILLED")
    else:
        print(name, ": SURVIVED")

print()
print("Total mutants:", len(mutants))
print("Killed:", killed)
print("Survived:", len(mutants) - killed)
print("Mutation score:", str(round(killed / len(mutants) * 100)) + "%")

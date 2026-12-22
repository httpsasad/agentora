import 'package:flutter/material.dart';
import 'services/api.dart';

void main() => runApp(const AgentoraApp());

class AgentoraApp extends StatelessWidget {
  const AgentoraApp({super.key});
  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Agentora Owner',
        theme: ThemeData(colorSchemeSeed: const Color(0xFF0066FF), useMaterial3: true),
        home: const LoginScreen(),
      );
}

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});
  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final email = TextEditingController(text: 'demo@agentora.example');
  final password = TextEditingController(text: 'Demo1234!');
  String error = '';
  bool busy = false;

  Future<void> login() async {
    setState(() { busy = true; error = ''; });
    try {
      final data = await Api.login(email.text.trim(), password.text);
      if (!mounted) return;
      Navigator.pushReplacement(context,
          MaterialPageRoute(builder: (_) => HomeScreen(business: data['business'])));
    } catch (e) {
      setState(() => error = e.toString());
    } finally {
      if (mounted) setState(() => busy = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        body: Padding(
          padding: const EdgeInsets.all(28),
          child: Column(mainAxisAlignment: MainAxisAlignment.center,
              crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            const Text('Agentora', style: TextStyle(fontSize: 42, fontWeight: FontWeight.w900, color: Color(0xFF0066FF))),
            const Text('Owner app — chats, leads and analytics for your AI assistant.'),
            const SizedBox(height: 28),
            TextField(controller: email, decoration: const InputDecoration(labelText: 'Email', border: OutlineInputBorder())),
            const SizedBox(height: 14),
            TextField(controller: password, obscureText: true,
                decoration: const InputDecoration(labelText: 'Password', border: OutlineInputBorder())),
            if (error.isNotEmpty) Padding(padding: const EdgeInsets.only(top: 12),
                child: Text(error, style: const TextStyle(color: Colors.red))),
            const SizedBox(height: 20),
            FilledButton(onPressed: busy ? null : login,
                child: Text(busy ? 'Logging in…' : 'Login')),
            const SizedBox(height: 12),
            const Text('DEMO login is prefilled. Start the backend first (see README).',
                textAlign: TextAlign.center),
          ]),
        ),
      );
}

class HomeScreen extends StatefulWidget {
  final Map<String, dynamic> business;
  const HomeScreen({super.key, required this.business});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int tab = 0;
  Map<String, dynamic>? stats;
  List<dynamic> leads = [];
  List<dynamic> chats = [];

  @override
  void initState() { super.initState(); load(); }

  Future<void> load() async {
    try {
      final s = await Api.get('/api/analytics');
      final l = await Api.get('/api/leads');
      final c = await Api.get('/api/chats');
      setState(() { stats = s; leads = l; chats = c; });
    } catch (_) { /* screens show empty states if the API is unreachable */ }
  }

  Widget statCard(String label, Object? value) => Card(
        child: Padding(padding: const EdgeInsets.all(18),
            child: Column(children: [
              Text('${value ?? 0}', style: const TextStyle(fontSize: 32, fontWeight: FontWeight.w900, color: Color(0xFF0066FF))),
              Text(label),
            ])),
      );

  @override
  Widget build(BuildContext context) {
    final pages = [
      // Dashboard
      ListView(padding: const EdgeInsets.all(18), children: [
        Text(widget.business['name'] ?? 'My Business',
            style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w800)),
        const SizedBox(height: 16),
        GridView.count(crossAxisCount: 2, shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(), children: [
          statCard('Total chats', stats?['total_chats']),
          statCard('Leads captured', stats?['total_leads']),
          statCard('Unanswered', stats?['unanswered']),
          statCard('Needs human', stats?['needs_human']),
        ]),
        FilledButton(onPressed: load, child: const Text('Refresh')),
      ]),
      // Leads
      leads.isEmpty
          ? const Center(child: Text('No leads yet.'))
          : ListView.builder(itemCount: leads.length, itemBuilder: (_, i) {
              final l = leads[i];
              return ListTile(
                leading: const Icon(Icons.person_search),
                title: Text((l['name'] as String?)?.isNotEmpty == true ? l['name'] : (l['email'] ?? 'Lead')),
                subtitle: Text('${l['phone'] ?? ''} ${l['email'] ?? ''}\n${l['message'] ?? ''}'),
                isThreeLine: true,
              );
            }),
      // Chats
      chats.isEmpty
          ? const Center(child: Text('No chats yet.'))
          : ListView.builder(itemCount: chats.length, itemBuilder: (_, i) {
              final c = chats[i];
              final msgs = (c['messages'] as List).map((m) => '${m['role']}: ${m['content']}').join('\n');
              return ExpansionTile(
                title: Text('Chat #${c['id']}${c['needs_human'] == true ? ' · Needs human' : ''}'),
                children: [Padding(padding: const EdgeInsets.all(16), child: Text(msgs))],
              );
            }),
    ];
    return Scaffold(
      appBar: AppBar(title: const Text('Agentora Owner'), actions: [
        IconButton(icon: const Icon(Icons.logout), onPressed: () async {
          await Api.logout();
          if (!mounted) return;
          Navigator.pushReplacement(context,
              MaterialPageRoute(builder: (_) => const LoginScreen()));
        }),
      ]),
      body: pages[tab],
      bottomNavigationBar: NavigationBar(
        selectedIndex: tab,
        onDestinationSelected: (i) => setState(() => tab = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.dashboard), label: 'Dashboard'),
          NavigationDestination(icon: Icon(Icons.person_search), label: 'Leads'),
          NavigationDestination(icon: Icon(Icons.chat), label: 'Chats'),
        ],
      ),
    );
  }
}

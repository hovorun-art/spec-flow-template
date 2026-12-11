"""reviewers: the brief-reviewer starts at most twice per change; a recheck goes to the same agent."""
from checks import reviewers
from tests.support import Project, TempDirs, init_repo, tool_event, write


class ReviewersTest(TempDirs):
    def setUp(self):
        self.repo = self.tmp()
        write(f'{self.repo}/openspec/changes/orders/brief.md', 'Goal\n')
        write(f'{self.repo}/openspec/changes/invoices/brief.md', 'Goal\n')
        write(f'{self.repo}/openspec/changes/orders-ui/brief.md', 'Goal\n')
        init_repo(self.repo)

    def start(self, prompt, agent='spec-flow:brief-reviewer'):
        event = tool_event('Agent', self.repo, subagent_type=agent, prompt=prompt, description='review')
        return reviewers.check(event, Project(self.repo))

    def test_the_first_two_starts_on_a_change_pass(self):
        first = self.start('orders').decision
        second = self.start('orders').decision

        self.assertEqual([first, second], ['none', 'none'])

    def test_a_third_start_on_the_same_change_is_denied(self):
        self.start('orders')
        self.start('orders')

        self.assertEqual(self.start('orders').decision, 'deny')

    def test_the_refusal_points_at_sendmessage_and_to_confirm(self):
        self.start('orders')
        self.start('orders')

        reason = self.start('orders').reason

        self.assertIn('SendMessage', reason)
        self.assertIn('To confirm', reason)

    def test_a_denied_start_is_not_counted(self):
        self.start('orders')
        self.start('orders')
        self.start('orders')

        self.assertEqual(reviewers.starts(self.repo), ['orders', 'orders'])

    def test_starts_are_counted_per_change(self):
        self.start('Change: orders')
        self.start('Change: orders')

        self.assertEqual(self.start('Change: invoices').decision, 'none')

    def test_the_longer_of_two_overlapping_names_is_counted(self):
        self.start('Change: orders-ui')

        self.assertEqual(reviewers.starts(self.repo), ['orders-ui'])

    def test_other_agents_are_not_counted(self):
        self.start('orders', agent='spec-flow:change-verifier')
        self.start('orders', agent='spec-flow:change-verifier')

        self.assertEqual(self.start('orders', agent='spec-flow:change-verifier').decision, 'none')

    def test_a_start_that_names_no_active_change_is_not_counted(self):
        self.start('review the brief')

        self.assertEqual(reviewers.starts(self.repo), [])

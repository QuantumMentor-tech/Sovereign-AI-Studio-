# Tool Invocation Lifecycle

`created -> validating -> (authorized | rejected)`
`authorized -> queued -> (running | cancelled)`
`running -> (succeeded | failed | timed-out | cancelling)`
`cancelling -> cancelled`
Terminal states cannot transition again.

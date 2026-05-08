My IBM  Log in  Subscribe
#  What are AI agents? 
By [Anna Gutowska](https://www.ibm.com/think/author/anna-gutowska)
##  AI agents defined 
An [artificial intelligence (AI)](https://www.ibm.com/think/topics/artificial-intelligence) agent is a system that autonomously performs tasks by designing [workflows](https://www.ibm.com/think/topics/agentic-workflows) with available tools.
AI agents can encompass a wide range of functions beyond natural language processing including decision-making, problem-solving, interacting with external environments and performing actions.
AI agents solve complex tasks across enterprise applications, including software design, IT automation, code generation and conversational assistance. They use the advanced natural language processing techniques of large language models (LLMs) to comprehend and respond to user inputs step-by-step and determine when to call on external tools.
##  How AI agents work 
At the core of AI agents are [large language models (LLMs)](https://www.ibm.com/think/topics/large-language-models). For this reason, AI agents are often referred to as LLM agents. Traditional LLMs, such as [IBM Granite® models](https://www.ibm.com/granite), produce their responses based on the data used to train them and are bounded by knowledge and reasoning limitations. In contrast, agentic technology uses [tool calling](https://www.ibm.com/think/topics/tool-calling) on the backend to obtain up-to-date information, optimize workflows and create subtasks autonomously to achieve complex goals.
In this process, the autonomous agent learns to adapt to user expectations over time. The agent’s ability to store past interactions in [memory](https://www.ibm.com/think/topics/ai-agent-memory) and plan future actions encourages a personalized experience and comprehensive responses.1 This tool calling can be achieved without human intervention and broadens the possibilities for real-world applications of these AI systems. These three stages or [agentic components](https://www.ibm.com/think/topics/components-of-ai-agents) define how agents operate:
### Goal initialization and planning
Although AI agents are autonomous in their decision-making processes, they require goals and predefined rules defined by humans.2 There are three main influences on autonomous agent behavior:
  * The team of developers that design and train the [agentic AI](https://www.ibm.com/think/topics/agentic-ai) system. 
  * The team that deploys the agent and provides the user with access to it.
  * The user that provides the AI agent with specific goals to accomplish and establishes available tools to use.


Given the user's goals and the agent’s available tools, the AI agent then performs task decomposition to improve performance.3 Essentially, the agent creates a plan of specific tasks and subtasks to accomplish the complex goal.
For simple tasks, planning is not a necessary step. Instead, an agent can iteratively reflect on its responses and improve them without planning its next steps.
### Reasoning with available tools
AI agents base their actions on the information that they perceive. However, they often lack the full knowledge required to tackle every subtask within a complex goal. To bridge this gap, they turn to available tools such as external datasets, web searches, APIs and even other agents.
When the missing information is gathered, the agent updates its knowledge base and engages in [agentic reasoning](https://www.ibm.com/think/topics/agentic-reasoning). This process involves continuously reassessing its plan of action and making self-corrections, which enables more informed and adaptive decision-making.
To help illustrate this process, imagine a user planning their vacation. The user tasks an AI agent with predicting which week in the next year would likely have the best weather for their surfing trip in Greece. 
Because the LLM model at the core of the agent does not specialize in weather patterns, it cannot rely solely on its internal knowledge. Therefore, the agent gathers information from an external database containing daily weather reports for Greece over the past several years.
Despite acquiring this new information, the agent still cannot determine the optimal weather conditions for surfing and so, the next subtask is created. For this subtask, the agent communicates with an external agent that specializes in surfing. Let’s say that in doing so, the agent learns that high tides and sunny weather with little to no rain provide the best surfing conditions.
The agent can now combine the information it has learned from its tools to identify patterns. It can predict which week next year in Greece will likely have high tides, sunny weather and a low chance of rain. These findings are then presented to the user. This sharing of information between tools is what allows AI agents to be more general purpose than traditional AI models.3
### Learning and reflection
AI agents use feedback mechanisms, such as other AI agents and human-in-the-loop (HITL) to improve the accuracy of their responses. Let’s return to our previous surfing example to highlight this process. After the agent forms its response to the user, it stores the learned information along with the user’s feedback to improve performance and adjust to user preferences for future goals.
If other agents were used to reach the goal, their feedback might also be used. Multi-agent feedback can be especially useful in minimizing the time that human users spend providing direction. However, users can also provide feedback throughout the agent’s actions and internal reasoning to better align the results with the intended goal.2
Feedback mechanisms improve the AI agent’s reasoning and accuracy, which is commonly referred to as iterative refinement.3 To avoid repeating the same mistakes, AI agents can also store data about solutions to previous obstacles in a knowledge base.
## Join over 100,000 subscribers who read the latest news in tech
Stay up to date on the most important—and intriguing—industry trends on AI, automation, data and beyond with the Think Newsletter, delivered twice weekly. See the [IBM Privacy Statement](https://www.ibm.com/us-en/privacy).
## Thank you! 
You are subscribed.
##  Agentic versus nonagentic AI chatbots 
[AI chatbots](https://www.ibm.com/think/topics/chatbots) use [conversational AI](https://www.ibm.com/think/topics/conversational-ai) techniques such as [natural language processing](https://www.ibm.com/think/topics/natural-language-processing) (NLP) to understand user questions and automate responses to them. These chatbots are a modality whereas agency is a technological framework.
Nonagentic AI chatbots are ones without available tools, memory or reasoning. They can reach only short-term goals and cannot plan ahead. As we know them, nonagentic chatbots require continuous user input to respond.
They can produce responses to common prompts that most likely align with user expectations but perform poorly on questions unique to the user and their data. Because these chatbots do not hold memory, they cannot learn from their mistakes if their responses are unsatisfactory.
In contrast, agentic AI chatbots learn to adapt to user expectations over time, providing a more personalized experience and comprehensive responses. They can complete complex tasks by creating subtasks without human intervention and considering different plans. These plans can also be self-corrected and updated as needed. Agentic AI chatbots, unlike nonagentic ones, assess their tools and use their available resources to complete information gaps.
AI agents 
###  What are AI agents? 
From monolithic models to compound AI systems, discover how AI agents integrate with databases and external tools to enhance problem-solving capabilities and adaptability.
[ Learn more  ](https://www.ibm.com/think/topics/ai-agents)
##  Reasoning paradigms 
There is not one standard architecture for building AI agents. Several paradigms exist for solving multistep problems.
### ReAct (reasoning and action)
With the [ReAct paradigm](https://www.ibm.com/think/topics/react-agent), we can instruct agents to “think” and plan after each action taken and with each tool response to decide which tool to use next. These loops, known as Think-Act-Observe, are used to solve problems step by step and iteratively improve upon responses.
Through the prompt structure, agents can be instructed to reason slowly and to display each “thought.”4 The agent’s verbal reasoning gives insight into how responses are formulated. In this framework, agents continuously update their context with new reasoning. This approach can be interpreted as a form of [Chain-of-Thought prompting](https://www.ibm.com/think/topics/chain-of-thoughts).
### ReWOO (reasoning without observation)
The ReWOO method, unlike ReAct, eliminates the dependence on tool outputs for action planning. Instead, agents plan upfront. Redundant tool usage is avoided by anticipating which tools to use upon receiving the initial prompt from the user. This approach is desirable from a human-centered perspective because the user can confirm the plan before it is executed.
The ReWOO workflow is made up of three modules. In the planning module, the agent anticipates its next steps given a user's prompt. The next stage entails collecting the outputs produced by calling these tools. Lastly, the agent pairs the initial plan with the tool outputs to formulate a response. This planning ahead can greatly reduce token usage and computational complexity and the repercussions of intermediate tool failure.5
##  Types of AI agents 
AI agents can be developed to have varying levels of capabilities. A simple agent might be preferred for straightforward goals to limit unnecessary computational complexity. In order of simplest to most advanced, there are 5 main [agent types](https://www.ibm.com/think/topics/ai-agent-types):
### 1. Simple reflex agents
Simple reflex agents are the simplest agent form that grounds actions on [perception](https://www.ibm.com/think/topics/ai-agent-perception). This agent does not hold any memory, nor does it interact with other agents if it is missing information. These agents function on a set of so-called reflexes or rules. This behavior means that the agent is preprogrammed to perform actions that correspond to certain conditions being met.
If the agent encounters a situation that it is not prepared for, it cannot respond appropriately. The agents are effective in environments that are fully observable granting access to all necessary information.6
**Example** : If it is 8 PM, then the heating is activated—for instance, a thermostat that turns on the heating system at a set time every night.  

![Illustration of Simple reflex agent diagram](https://assets.ibm.com/is/image/ibm/ai-agents-image1:16x9?fmt=png-alpha&dpr=on%2C1&wid=320&hei=180) Simple reflex agent diagram 
### 2. Model-based reflex agents
Model-based reflex agents use both their current perception and memory to maintain an internal model of the world. As the agent continues to receive new information, the model is updated. The agent’s actions depend on its model, reflexes, previous precepts and current state.
These agents, unlike simple reflex agents, can store information in memory and can operate in environments that are partially observable and changing. However, they are still limited by their set of rules.6
**Example** : A robot vacuum cleaner. As it cleans a dirty room, it senses obstacles such as furniture and adjusts around them. The robot also stores a model of the areas that it has already cleaned to not get stuck in a loop of repeated cleaning.
![Illustration of Model-based reflex agent diagram](https://assets.ibm.com/is/image/ibm/ai-agents-image2:16x9?fmt=png-alpha&dpr=on%2C1&wid=320&hei=180) Model-based reflex agent diagram 
### 3. Goal-based agents
Goal-based agents have an internal model of the world and also a goal or set of goals. These agents search for action sequences that reach their goal and plan these actions before acting on them. This search and planning improve their effectiveness when compared to simple and model-based reflex agents.7
**Example** : A navigation system that recommends the fastest route to your destination. The model considers various routes that reach your destination, or in other words, your goal. In this example, the agent’s condition-action rule states that if a quicker route is found, the agent recommends that one instead.
![Illustration of Goal-based agent diagram](https://assets.ibm.com/is/image/ibm/ai-agents-image3:16x9?fmt=png-alpha&dpr=on%2C1&wid=320&hei=180) Goal-based agent diagram 
### 4. Utility-based agents
Utility-based agents select the sequence of actions that reach the goal and also maximize utility or reward. Utility is calculated through a utility function. This function assigns a utility value, a metric measuring the usefulness of an action or how “happy” makes the agent, to each scenario based on a set of fixed criteria.
The criteria can include factors such as progression toward the goal, time requirements or computational complexity. The agent then selects the actions that maximize the expected utility. Hence, these agents are useful in cases where multiple scenarios achieve a wanted goal and an optimal one must be selected.7
**Example** : A navigation system that recommends the route to your destination that optimizes fuel efficiency and minimizes the time spent in traffic and the cost of tolls. This agent measures utility through this set of criteria to select the most favorable route.
![Illustration of Utility-based agent diagram](https://assets.ibm.com/is/image/ibm/ai-agents-image4:16x9?fmt=png-alpha&dpr=on%2C1&wid=320&hei=180) Utility-based agent diagram 
### 5. Learning agents
Learning agents hold the same capabilities as the other agent types but are unique in their ability to learn. New experiences are added to their initial knowledge base, which occurs autonomously. This learning enhances the agent’s ability to operate in unfamiliar environments. Learning agents might be utility or goal-based in their reasoning and are composed of four main elements:7
  * **Learning:** This process improves the agent’s knowledge by learning from the environment through its precepts and sensors.
  * **Critic:** This component provides feedback to the agent on whether the quality of its responses meets the performance standard.
  * **Performance:** This element is responsible for selecting actions upon learning.
  * **Problem generator:** This module creates various proposals for actions to be taken.


**Example** : Personalized recommendations on e-commerce sites. These agents track user activity and preferences in their memory. This information is used to recommend certain products and services to the user. The cycle repeats each time new recommendations are made. The user’s activity is continuously stored for learning purposes. In doing so, the agent improves its accuracy over time.
![Learning agent diagram](https://assets.ibm.com/is/image/ibm/ai-agents-image5:16x9?fmt=png-alpha&dpr=on%2C1&wid=320&hei=180) Learning agent diagram 
### Use cases of AI agents
Customer experience 
AI agents can be integrated into websites and apps to enhance the customer experience by serving as a virtual assistant, providing mental health support, simulating interviews and other related tasks.8 There are many no-code templates for user implementation, making the process of creating these AI agents even easier.
Healthcare 
AI agents can be used for various real-world healthcare applications. [Multi-agent systems](https://www.ibm.com/think/topics/multiagent-system) can be useful for problem-solving in such settings. From treatment planning for patients in the emergency department to managing drug processes, these systems save the time and effort of medical professionals for more urgent tasks.9
Emergency response 
If there is a natural disaster, AI agents can use [deep learning](https://www.ibm.com/think/topics/deep-learning) algorithms to retrieve the information of users on social media sites that need rescue. The locations of these users can be mapped to assist rescue services in saving more people in less time. Therefore, AI agents can greatly benefit human life in both mundane, repetitive tasks and life-saving situations.10
Finance and supply chain 
Agents can be designed to analyze real-time financial data, anticipate future market trends and optimize [supply chain management](https://www.ibm.com/think/topics/supply-chain-management). The customizability of autonomous AI agents provides us with personalized outputs to our unique data. When working with financial data, it is important to enforce security measures for data privacy.
##  Benefits of AI agents 
### Task automation
With the ongoing advancements in [generative AI](https://www.ibm.com/think/topics/generative-ai) and [machine learning](https://www.ibm.com/think/topics/machine-learning), there is a growing interest in workflow optimization through AI, or [intelligent automation](https://www.ibm.com/think/topics/intelligent-automation). AI agents are AI tools that can automate complex tasks that would otherwise require human resources. This shift converts to goals being reached inexpensively, rapidly and at scale. In turn, these advancements mean human agents do not need to provide direction to the AI assistant for creating and navigating its tasks.
### Greater performance
Multi-agent frameworks tend to outperform singular agents.11 This is because the more plans of action are available to an agent, the more learning and reflection occur.
An AI agent incorporating knowledge and feedback from other AI agents specializing in related areas can be useful for information synthesis. This backend collaboration of AI agents and the ability to fill information gaps are unique to agentic frameworks, making them a powerful tool and a meaningful advancement in artificial intelligence.
### Quality of responses
AI agents provide responses that are more comprehensive, accurate and personalized to the user than traditional AI models. This adaptability is important to us as users because higher-quality responses typically yield a better customer experience. As previously described, this capability is made possible through exchanging information with other agents, through tools and updating their memory stream. These behaviors emerge on their own and are not preprogrammed.12
##  Risks and limitations 
### Multi-agent dependencies
Certain complex tasks require the knowledge of multiple AI agents. [Orchestration](https://www.ibm.com/think/topics/ai-agent-orchestration) of these multi-agent frameworks has a risk of malfunction. [Multi-agent systems](https://www.ibm.com/think/topics/multiagent-system) built on the same [foundation models](https://research.ibm.com/blog/what-are-foundation-models) might experience shared pitfalls. Such weaknesses can cause a system-wide failure of all involved agents or display vulnerability to adverse attacks.13 This highlights the importance of [data governance](https://www.ibm.com/think/topics/data-governance) in building foundation models and thorough training and testing processes.
### Infinite feedback loops
The convenience of the hands-off reasoning for human users enabled by AI agents also comes with its risks. Agents that are unable to create a comprehensive plan or reflect on their findings, might find themselves repeatedly calling the same tools, causing infinite feedback loops. To avoid these redundancies, some level of real-time human monitoring might be used.13
### Computational complexity
Building AI agents from scratch is both time-consuming and can also be computationally expensive. The resources required for training a high-performance agent can be extensive. In addition, depending on the complexity of the task, agents can take several days to complete tasks.12
### Data privacy
If mismanaged, the integration of AI agents with business processes and customer management systems can raise some serious security concerns. For example, imagine AI agents leading the software development process, taking coding copilots to the next level, or determining pricing for clients—without any human oversight or guardrails. The results of such scenarios might be detrimental due to the experimental and often unpredictable behavior of [agentic AI](https://www.ibm.com/think/topics/agentic-ai).
Therefore, it is essential for AI providers such as IBM, Microsoft and OpenAI to remain proactive. They must implement extensive security protocols to ensure that sensitive employee and customer data are securely stored. Responsible deployment practices are key to minimizing risk and maintaining trust in these rapidly evolving technologies.
##  Best practices 
### Activity logs
To address the concerns of multi-agent dependencies, developers can provide users with access to a log of agent actions.14 The actions can include the use of external tools and describe the external agents used to reach the goal. This transparency grants users insight into the iterative decision-making process, provides the opportunity to discover errors and builds trust.
### Interruption
Preventing autonomous AI agents from running for overly long periods of time is recommended. Particularly, in cases of unintended infinite feedback loops, changes in access to certain tools, or malfunctioning due to design flaws. One way to accomplish this goal is by implementing interruptibility.
Maintaining control of this decision involves allowing human users the option to gracefully interrupt a sequence of actions or the entire operation. Choosing if and when to interrupt an AI agent requires some thoughtfulness as some terminations can cause more harm than good. For instance, it might be safer to allow a faulty agent to continue assisting in a life-threatening emergency than to completely shut it down.5
### Unique agent identifiers
To mitigate the risk of agentic systems being used for malicious purposes, unique identifiers can be implemented. If these identifiers were required for agents to access external systems, tracing the origin of the agent’s developers, deployers and user would become easier.
This approach adds an essential layer of accountability. Traceability helps identify responsible parties when an agent causes malicious use or unintended harm. Ultimately, this kind of safeguard would foster a safer operational environment for AI agents.
### Human supervision
To assist in the learning process for AI agents, especially in their early stages in a new environment, it can be helpful to provide some level of human oversight. So, based on this guidance, the AI agent can compare its performance to the expected standard and make adjustments. This form of feedback is helpful in improving the agent’s adaptability to user preferences.5
Apart from this safeguard, it is best practice to require human approval before an AI agent takes highly impactful actions. For instance, actions ranging from sending mass emails to financial trading should require human confirmation.7 Some level of human monitoring is recommended for such high-risk domains.
Techsplainers | Podcast | What are AI agents? 
###  🔊 Listen: what are AI agents? 
Follow Techsplainers: [Spotify](https://open.spotify.com/show/1CuiV3XpXm68MxGpllQV4j), [Apple Podcasts](https://podcasts.apple.com/us/podcast/techsplainers-by-ibm/id1850811611), and [Casted](https://listen.casted.us/public/95/Techsplainers-by-IBM-28b0cf76).
[ Find more podcast episodes  ](https://www.ibm.com/think/podcasts/techsplainers)
##  Author 
[ Anna Gutowska ](https://www.ibm.com/think/author/anna-gutowska)
AI Engineer, Developer Advocate
IBM
Link copied 
[ ](https://www.linkedin.com/shareArticle?url=https://www.ibm.com/think/topics/ai-agents&title=AI%20agents) [ ](https://www.facebook.com/share.php?u=https://www.ibm.com/think/topics/ai-agents) [ ](https://x.com/intent/tweet?text=AI%20agents&url=https://www.ibm.com/think/topics/ai-agents)
[ Guide  Start realizing ROI: A practical guide to agentic AI  Learn how to scale agentic AI for measurable ROI across your enterprise. This playbook outlines the top barriers that limit impact, how to effectively measure ROI and a practical framework to drive successful, enterprise-wide adoption. Get the guide ](https://www.ibm.com/forms/mkt-54067)
![Abstract portrayal of AI agent, shown in isometric view, acting as bridge between two systems](https://assets.ibm.com/is/image/ibm/ai4b_agents_iso?dpr=on%2C1&wid=320&hei=320)
[ Build, run and manage AI agents with watsonx Orchestrate ](https://www.ibm.com/products/watsonx-orchestrate)
##  Resources 
[ Learn how AI agents share information with other agents, humans, and systems, enabling coordinated action, decentralized problem_solving, and more effective task execution in complex environments. [ ](https://www.ibm.com/think/topics/ai-agent-communication#498277088 "How AI Agents Communicate and Collaborate") Read the article ](https://www.ibm.com/think/topics/ai-agent-communication#498277088)
[ Get a clear explanation of what AI agents are and what's involved in building them, from defining purpose and data sources to connecting models with tools and workflows for autonomous task execution. [ ](https://www.ibm.com/think/topics/how-to-build-an-ai-agent) Read the article ](https://www.ibm.com/think/topics/how-to-build-an-ai-agent)
[ Learn ways to use AI to be more creative and efficient. Start adapting to a future that involves working closely with AI agents. [ ](https://www.ibm.com/think/podcasts/ai-in-action/how-ai-agents-will-reinvent-productivity) Listen now ](https://www.ibm.com/think/podcasts/ai-in-action/how-ai-agents-will-reinvent-productivity)
[ Discover how watsonx agents, prebuilt and customizable AI agents within IBM watsonx Orchestrate, help automate business tasks, integrate with enterprise systems, and accelerate productivity with minimal manual intervention. [ ](https://www.ibm.com/think/topics/watsonx-agents) Read the article ](https://www.ibm.com/think/topics/watsonx-agents)
[ Buyer guide  How AI agents and assistants can benefit your organization  Dive into this comprehensive guide that breaks down key use cases and core capabilities, providing step-by-step recommendations to help you choose the right solutions for your business. Read the guide ](https://www.ibm.com/forms/mkt-53811)
[ Video  Reimagine business productivity with AI agents and assistants  Learn how AI agents and AI assistants can work together to achieve new levels of productivity. Watch now ](https://www.ibm.com/think/videos/ai-academy/reimagine-business-productivity-with-ai)
[ Demo  Try watsonx Orchestrate®  Explore how generative AI assistants can lighten your workload and improve productivity. Start the demo ](https://www.ibm.com/products/watsonx-orchestrate/demos)
[ Report  From AI projects to profits: How agentic AI can sustain financial returns  Learn how organizations are shifting from launching AI in disparate pilots to using it to drive transformation at the core. Read the report ](https://www.ibm.com/thought-leadership/institute-business-value/report/agentic-ai-profits)
[ Report  Omdia Report on empowered intelligence: The impact of AI agents  Discover how you can unlock the full potential of gen AI with AI agents. Read the report ](https://www.ibm.com/forms/mkt-53501)
[ Podcast  How AI agents will reinvent productivity  Learn ways to use AI to be more creative, efficient and start adapting to a future that involves working closely with AI agents. Listen now ](https://www.ibm.com/think/podcasts/ai-in-action/how-ai-agents-will-reinvent-productivity)
[ News  Ushering in the agentic enterprise: Putting AI to work across your entire technology estate  Stay updated about the new emerging AI agents, a fundamental breaking point in the AI revolution. Read the news ](https://www.ibm.com/new/announcements/productivity-revolution-with-ai-agents-that-work-across-stack)
[ Podcast  The future of agents, AI energy consumption, Anthropic computer use and Google watermarking AI-generated text  Stay ahead of the curve with our AI experts on this episode of Mixture of Experts as they dive deep into the future of AI agents and more. Listen now ](https://www.ibm.com/think/podcasts/mixture-of-experts/future-of-ai-agents-ai-energy-consumption-anthropic-computer-use-google-watermarking-ai)
[ Case study  How Comparus is using a "banking assistant"  Comparus used solutions from watsonx.ai® and impressively demonstrated the potential of conversational banking as a new interaction model. Read the case study ](https://www.ibm.com/case-studies/comparus-gmbh)
Related solutions 
##  Related solutions 
AI agents for business 
Build, deploy and manage powerful AI assistants and agents that automate workflows and processes with generative AI.
[ Explore watsonx Orchestrate  ](https://www.ibm.com/products/watsonx-orchestrate) IBM AI agent solutions 
Build the future of your business with AI solutions that you can trust.
[ Explore AI agent solutions  ](https://www.ibm.com/solutions/ai-agents) IBM Consulting AI services 
IBM Consulting AI services help reimagine how businesses work with AI for transformation.
[ Explore artificial intelligence services  ](https://www.ibm.com/consulting/artificial-intelligence)
Take the next step
Whether you choose to customize pre-built apps and skills or build and deploy custom agentic services using an AI studio, the IBM watsonx platform has you covered.
  1. [ ](https://www.ibm.com/products/watsonx-orchestrate)[ Explore watsonx Orchestrate ](https://www.ibm.com/products/watsonx-orchestrate)
  2. [ ](https://www.ibm.com/products/watsonx-ai)[ Explore watsonx.ai ](https://www.ibm.com/products/watsonx-ai)


#####  Footnotes 
1. Andrew Zhao, Daniel Huang, Quentin Xu, Matthieu Lin, Yong-Jin Liu and Gao Huang, “Expel: LLM agents are experiential learners,” Proceedings of the AAAI conference on artificial intelligence, Vol. 38, No. 17, pp. 19632-19642, 2024, <https://ojs.aaai.org/index.php/AAAI/article/view/29936>\  
2. Yonadov Shavit, Sandhini Agarwal, Miles Brundage, Steven Adler, Cullen O’Keefe, Rosie Campbell, Teddy Lee, Pamela Mishkin, Tyna Eloundou, Alan Hickey, Katarina Slama, Lama Ahmad, Paul McMillan, Alex Beutel, Alexandre Passos and David G. Robinson, “Practices for governing agentic AI Systems,” OpenAI, 2023, <https://arxiv.org/pdf/2401.13138v3>  
3. Tula Masterman, Sandi Besen, Mason Sawtell and Alex Chao, “The landscape of emerging AI agent architectures for reasoning, planning and tool calling: A Survey” arXiv preprint, 2024, <https://arxiv.org/abs/2404.11584>  
4. Gautier Dagan, Frank Keller and Alex Lascarides, “Dynamic planning with an LLM,” arXiv preprint, 2023 <https://arxiv.org/abs/2308.06391>  
5. Binfeng Xu, Zhiyuan Peng, Bowen Lei, Subhabrata Mukherjee, Yuchen Liu and Dongkuan Xu, “ReWOO: Decoupling reasoning from observations for efficient augmented language models,” arXiv preprint, 2023 <https://arxiv.org/abs/2305.18323>  
6. Sebastian Schmid, Daniel Schraudner and Andreas Harth, “Performance comparison of simple reflex agents using stigmergy with model-based agents in self-organizing transportation.” IEEE International conference on autonomic computing and self-organizing systems companion, pp. 93–98, 2021, <https://ieeexplore.ieee.org/document/9599196>  
7. Veselka Sasheva Petrova-Dimitrova, “Classifications of intelligence agents and their applications,” Fundamental sciences and applications, Vol. 28, No. 1, 2022.  
8. Lei Wang, Chen Ma, Xueyang Feng, Zeyu Zhang, Hao Yang, Jingsen Zhang, Zhiyuan Chen, Jiakai Tang, Xu Chen, Yankai Lin, Wayne Xin Zhao, Zhewei Wei and Jirong Wen, “A survey on large language model based autonomous agents,” Frontiers of computer science, Vol. 18, No. 6, 2024, <https://link.springer.com/article/10.1007/s11704-024-40231-1>  
9. Jaya R. Haleema, Haleema, N. C. S. N. Narayana, “Enhancing a traditional health care system of an organization for better service with agent technology by ensuring confidentiality of patients’ medical information,” Cybernetics and information technologies, Vol. 12, No. 3, pp.140-156, 2013, <https://sciendo.com/article/10.2478/cait-2013-0031>  
10. Jingwei Huang, Wael Khallouli, Ghaith Rabadi and Mamadou Seck, “Intelligent agent for hurricane emergency identification and text information extraction from streaming social media big data,” International journal of critical infrastructures, Vol. 19, No. 2, pp. 124–139, 2023, <https://arxiv.org/abs/2106.07114>  
11. Junyou Li, Qin Zhang, Yangbin Yu, Qiang Fu and Deheng Ye. “More agents is all you need.” arXiv preprint, 2024, <https://arxiv.org/abs/2402.05120>  
12. Joon Sung Park, Joseph O’Brien, Carrie Jun Cai, Meredith Ringel Morris, Percy Liang and Michael S. Bernstein, “Generative agents: Interactive simulacra of human behavior,” Proceedings of the 36th annual ACM symposium on user interface software and technology, pp. 1–22, 2023, <https://dl.acm.org/doi/10.1145/3586183.3606763>  
13. Alan Chan, Carson Ezell, Max Kaufmann, Kevin Wei, Lewis Hammond, Herbie Bradley, Emma Bluemke, Nitarshan Rajkumar, David Krueger, Noam Kolt, Lennart Heim and Markus Anderljung, “Visibility into AI agents,” The 2024 ACM Conference on fairness, accountability and transparency, pp. 958–973, 2024, <https://arxiv.org/abs/2401.13138>  
14. Devjeet Roy, Xuchao Zhang, Rashi Bhave, Chetan Bansal, Pedro Las-Casas, Rodrigo Fonseca and Saravan Rajmohan, “Exploring LLM-based agents for root cause analysis,” arXiv preprint, 2024, <https://arxiv.org/abs/2403.04123>
Products Consulting services Industries Case studies Financing Research LinkedIn X Instagram YouTube Podcasts Business partners Documentation Events Newsletters Support TechXchange community Overview Careers Investor relations Leadership Newsroom Security, privacy and trust United States — English Contact IBM Privacy Terms of use Accessibility
[![close icon](https://consent.trustarc.com/get?name=ibm_close_icon.svg)](https://www.ibm.com/think/topics/ai-agents)
IBM web domains
ibm.com, ibm.org, ibm-zcouncil.com, insights-on-business.com, jazz.net, mobilebusinessinsights.com, promontory.com, proveit.com, ptech.org, s81c.com, securityintelligence.com, skillsbuild.org, softlayer.com, storagecommunity.org, think-exchange.com, thoughtsoncloud.com, alphaevents.webcasts.com, ibm-cloud.github.io, ibmbigdatahub.com, bluemix.net, mybluemix.net, ibm.net, ibmcloud.com, galasa.dev, blueworkslive.com, swiss-quantum.ch, blueworkslive.com, cloudant.com, ibm.ie, ibm.fr, ibm.com.br, ibm.co, ibm.ca, community.watsonanalytics.com, datapower.com, skills.yourlearning.ibm.com, bluewolf.com, carbondesignsystem.com, openliberty.io 
![close icon](https://consent.trustarc.com/get?name=ibm_close_icon.svg)
About cookies on this site Our websites require some cookies to function properly (required). In addition, other cookies may be used with your consent to analyze site usage, improve the user experience and for advertising. For more information, please review your cookie preferences options. By visiting our website, you agree to our processing of information as described in IBM’s[privacy statement](https://www.ibm.com/privacy).  To provide a smooth navigation, your cookie preferences will be shared across the IBM web domains listed [here](https://www.ibm.com/think/topics/ai-agents#truste_domain_list).
Accept all More options
![](https://id.rlcdn.com/464526.gif)![](https://b.videoamp.com/d2/90350c0e-d7cb-4928-9569-1808368541a1/10300/impression?bwb=35&vpxid=10300&dnt=false&cevt=AI_AGENTS_PAGE_LOAD)
![](https://bat.bing.com/action/0?ti=146001191&Ver=2&mid=013fa285-0f0a-4947-8aee-f7a7f03da197&bo=1&sid=9522aff02da611f180518956e2c12301&vid=9522dd902da611f197c22b1591c4dfc9&vids=1&msclkid=N&uach=pv%3D10.0&pi=918639831&lg=en-US&sw=1920&sh=1080&sc=24&tl=What%20Are%20AI%20Agents%3F%20%7C%20IBM&kw=AI%20agents,Agentic%20reasoning,AI%20agent%20development,AI%20agent%20frameworks&p=https%3A%2F%2Fwww.ibm.com%2Fthink%2Ftopics%2Fai-agents&r=&lt=4713&evt=pageLoad&sv=2&cdb=AQwR&rn=948846)

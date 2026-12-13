/** the provider activity pie of the history page, its values from the json element just before this script */
(function(){
	var data = JSON.parse(document.currentScript.previousElementSibling.textContent);
	Plotly.newPlot('plot-canvas', [
		{
			values: data.values.map(Number),
			labels: data.labels,
			name: 'SickGear provider activity',
			hoverinfo: 'label+percent+name',
			domain: {x: [0, .5]},
			hole: .42,
			type: 'pie'
		}
	],
	{title: data.title,
	annotations: [{font: {size: 14}, showarrow: false, text: 'Activity', x: 0.16, y: 0.5}]
	}, {displaylogo: !1, showLink: !1});
})();
